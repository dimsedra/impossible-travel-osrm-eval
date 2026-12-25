"""Read-only EXIF metadata extraction, Pilar 1 evidence gating, SHA-256 verification, and Day 1/2 split."""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.scoring import classify_distance_band, haversine_km

EXIF_TIMESTAMP_FORMAT = "%Y:%m:%d %H:%M:%S"
# Pilar 1 strictly allows EXIF capture timestamps only — never OS fileDate fallbacks.
ALLOWED_TIMESTAMP_TAGS = ("DateTimeOriginal", "CreateDate", "DateTime")


@dataclass(frozen=True)
class PhotoRecord:
    """Trusted photo metadata record that has passed the Pilar 1 evidence gate."""

    file_path: str
    filename: str
    sha256: str
    timestamp: datetime
    timestamp_raw: str
    timestamp_source: str
    latitude: float
    longitude: float
    make: str | None
    model: str | None


@dataclass(frozen=True)
class RejectedPhoto:
    """Photo rejected at the Pilar 1 boundary with an explicit reason."""

    file_path: str
    filename: str
    reason: str


@dataclass(frozen=True)
class PhotoPair:
    """Chronologically consecutive intra-day photo pair."""

    split: str
    pair_index: int
    day: str
    photo_a_filename: str
    photo_a_path: str
    photo_a_timestamp: str
    photo_a_lat: float
    photo_a_lon: float
    photo_b_filename: str
    photo_b_path: str
    photo_b_timestamp: str
    photo_b_lat: float
    photo_b_lon: float
    delta_t_sec: float
    d_haversine_km: float
    distance_band: str


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a file in read-only streaming mode."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _parse_exif_timestamp(raw_record: dict[str, Any]) -> tuple[datetime, str, str] | tuple[None, None, str]:
    """Parse an allowed EXIF timestamp tag without falling back to OS file dates."""
    for tag in ALLOWED_TIMESTAMP_TAGS:
        value = raw_record.get(tag)
        if value is None:
            continue
        text = str(value).strip()
        if not text:
            continue
        if text.startswith("0000:00:00"):
            return None, None, f"invalid_exif_timestamp:{tag}={text}"
        # Strip optional subsecond suffix if present (e.g. "2019:03:19 10:35:48.123")
        base_text = text.split(".", 1)[0]
        try:
            parsed = datetime.strptime(base_text, EXIF_TIMESTAMP_FORMAT)
        except ValueError:
            return None, None, f"malformed_exif_timestamp:{tag}={text}"
        return parsed, text, tag
    return None, None, "missing_exif_timestamp"


def _parse_gps_pair(raw_record: dict[str, Any]) -> tuple[float, float] | tuple[None, str]:
    """Parse numeric WGS84 latitude/longitude and reject missing, out-of-range, or (0, 0) coords."""
    raw_lat = raw_record.get("GPSLatitude")
    raw_lon = raw_record.get("GPSLongitude")
    if raw_lat is None or raw_lon is None:
        return None, "missing_gps"
    if isinstance(raw_lat, bool) or isinstance(raw_lon, bool):
        return None, "invalid_gps_type"
    try:
        lat = float(raw_lat)
        lon = float(raw_lon)
    except (TypeError, ValueError):
        return None, "invalid_gps_type"
    if not (math.isfinite(lat) and math.isfinite(lon)):
        return None, "non_finite_gps"
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
        return None, "out_of_range_gps"
    if lat == 0.0 and lon == 0.0:
        return None, "zero_island_gps"
    return lat, lon


def parse_exif_record(raw_record: dict[str, Any], sha256: str) -> PhotoRecord | RejectedPhoto:
    """Enforce Pilar 1 at the entry boundary: parse raw ExifTool dict into PhotoRecord or RejectedPhoto."""
    source_file = str(raw_record.get("SourceFile", "")).strip()
    if not source_file:
        raise ValueError("ExifTool record is missing required 'SourceFile' field")
    filename = Path(source_file).name

    ts, ts_raw, ts_source_or_err = _parse_exif_timestamp(raw_record)
    if ts is None or ts_raw is None:
        return RejectedPhoto(file_path=source_file, filename=filename, reason=ts_source_or_err)

    gps_result = _parse_gps_pair(raw_record)
    if gps_result[0] is None:
        return RejectedPhoto(file_path=source_file, filename=filename, reason=gps_result[1])
    lat, lon = gps_result

    make = raw_record.get("Make")
    model = raw_record.get("Model")
    return PhotoRecord(
        file_path=source_file,
        filename=filename,
        sha256=sha256,
        timestamp=ts,
        timestamp_raw=ts_raw,
        timestamp_source=ts_source_or_err,
        latitude=lat,
        longitude=lon,
        make=str(make).strip() if make is not None else None,
        model=str(model).strip() if model is not None else None,
    )


def run_exiftool_readonly(archive_dir: Path) -> list[dict[str, Any]]:
    """Invoke exiftool in read-only JSON numeric mode over archive_dir."""
    if not archive_dir.is_dir():
        raise FileNotFoundError(f"Archive directory not found: {archive_dir}")

    cmd = [
        "exiftool",
        "-r",
        "-j",
        "-n",
        "-DateTimeOriginal",
        "-CreateDate",
        "-DateTime",
        "-GPSLatitude",
        "-GPSLongitude",
        "-Make",
        "-Model",
        "-FileType",
        str(archive_dir),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"exiftool failed (exit {result.returncode}): {result.stderr.strip()}")
    payload = json.loads(result.stdout)
    if not isinstance(payload, list):
        raise RuntimeError(f"Unexpected exiftool JSON output type: {type(payload).__name__}")
    return payload


def ingest_archive(archive_dir: Path) -> tuple[list[PhotoRecord], list[RejectedPhoto]]:
    """Read-only ingest of an image archive: compute SHA-256 and apply the Pilar 1 gate."""
    raw_records = run_exiftool_readonly(archive_dir)
    accepted: list[PhotoRecord] = []
    rejected: list[RejectedPhoto] = []

    for raw in raw_records:
        source_file = Path(raw["SourceFile"])
        digest = compute_sha256(source_file)
        parsed = parse_exif_record(raw, sha256=digest)
        if isinstance(parsed, PhotoRecord):
            accepted.append(parsed)
        else:
            rejected.append(parsed)

    # Chronological order strictly by EXIF timestamp, with filename as deterministic tie-breaker.
    accepted.sort(key=lambda r: (r.timestamp, r.filename))
    return accepted, rejected


def build_day_split_pairs(
    records: list[PhotoRecord],
    day1_date: str = "2019-03-19",
    day2_date: str = "2019-03-20",
) -> tuple[list[PhotoPair], list[PhotoPair], list[tuple[str, str]]]:
    """Form consecutive intra-day pairs for Day 1 (calibration) and Day 2 (held-out test).

    Cross-day transitions (such as the overnight gap between Day 1 and Day 2) are dropped
    and returned explicitly for audit logging.
    """
    ordered = sorted(records, key=lambda r: (r.timestamp, r.filename))

    day1_records = [r for r in ordered if r.timestamp.date().isoformat() == day1_date]
    day2_records = [r for r in ordered if r.timestamp.date().isoformat() == day2_date]
    other_dates = sorted(
        {
            r.timestamp.date().isoformat()
            for r in ordered
            if r.timestamp.date().isoformat() not in {day1_date, day2_date}
        }
    )
    if other_dates:
        raise ValueError(f"Unexpected photo dates outside ({day1_date}, {day2_date}): {other_dates}")

    dropped_cross_day: list[tuple[str, str]] = []
    for a, b in zip(ordered, ordered[1:]):
        if a.timestamp.date() != b.timestamp.date():
            dropped_cross_day.append((a.filename, b.filename))

    day1_pairs = _make_pairs(day1_records, split="day1_calibration", day=day1_date)
    day2_pairs = _make_pairs(day2_records, split="day2_test", day=day2_date)
    return day1_pairs, day2_pairs, dropped_cross_day


def _make_pairs(records: list[PhotoRecord], split: str, day: str) -> list[PhotoPair]:
    pairs: list[PhotoPair] = []
    for idx, (a, b) in enumerate(zip(records, records[1:])):
        delta_t_sec = (b.timestamp - a.timestamp).total_seconds()
        d_km = haversine_km(a.latitude, a.longitude, b.latitude, b.longitude)
        band = classify_distance_band(d_km)
        pairs.append(
            PhotoPair(
                split=split,
                pair_index=idx,
                day=day,
                photo_a_filename=a.filename,
                photo_a_path=a.file_path,
                photo_a_timestamp=a.timestamp_raw,
                photo_a_lat=a.latitude,
                photo_a_lon=a.longitude,
                photo_b_filename=b.filename,
                photo_b_path=b.file_path,
                photo_b_timestamp=b.timestamp_raw,
                photo_b_lat=b.latitude,
                photo_b_lon=b.longitude,
                delta_t_sec=delta_t_sec,
                d_haversine_km=d_km,
                distance_band=band,
            )
        )
    return pairs


def photos_to_dataframe(records: list[PhotoRecord]) -> pd.DataFrame:
    """Convert accepted PhotoRecords to a flat pandas DataFrame for CSV export."""
    rows = []
    for r in records:
        row = asdict(r)
        row["timestamp"] = r.timestamp.isoformat(sep=" ")
        rows.append(row)
    return pd.DataFrame(rows)


def pairs_to_dataframe(pairs: list[PhotoPair]) -> pd.DataFrame:
    """Convert PhotoPairs to a flat pandas DataFrame for CSV export."""
    return pd.DataFrame([asdict(p) for p in pairs])
