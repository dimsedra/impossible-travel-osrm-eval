"""Unit tests for Stage 1: Pilar 1 boundary parsing, chronological split, Haversine, and distance bands."""

from __future__ import annotations

import math
from datetime import datetime

import pytest

from src.exif_ingest import (
    PhotoRecord,
    RejectedPhoto,
    build_day_split_pairs,
    parse_exif_record,
)
from src.scoring import (
    classify_distance_band,
    haversine_km,
    haversine_speed_kmh,
    osrm_duration_ratio,
)


def _raw(
    source: str = "/archive/001.jpg",
    dto: str | None = "2019:03:19 10:35:48",
    lat: object = 55.8642,
    lon: object = -4.2518,
    **extra: object,
) -> dict[str, object]:
    record: dict[str, object] = {"SourceFile": source}
    if dto is not None:
        record["DateTimeOriginal"] = dto
    if lat is not None:
        record["GPSLatitude"] = lat
    if lon is not None:
        record["GPSLongitude"] = lon
    record.update(extra)
    return record


def test_parse_exif_record_accepts_valid_pilar1() -> None:
    parsed = parse_exif_record(_raw(Make="LGE", Model="Nexus 5X"), sha256="abc123")
    assert isinstance(parsed, PhotoRecord)
    assert parsed.filename == "001.jpg"
    assert parsed.timestamp == datetime(2019, 3, 19, 10, 35, 48)
    assert parsed.timestamp_source == "DateTimeOriginal"
    assert parsed.latitude == pytest.approx(55.8642)
    assert parsed.longitude == pytest.approx(-4.2518)
    assert parsed.make == "LGE"
    assert parsed.model == "Nexus 5X"


def test_parse_exif_record_rejects_missing_exif_timestamp_even_with_file_date() -> None:
    raw = _raw(dto=None, FileModifyDate="2019:03:19 10:35:48+00:00")
    parsed = parse_exif_record(raw, sha256="abc123")
    assert isinstance(parsed, RejectedPhoto)
    assert parsed.reason == "missing_exif_timestamp"


@pytest.mark.parametrize(
    "bad_ts,expected_prefix",
    [
        ("0000:00:00 00:00:00", "invalid_exif_timestamp"),
        ("not-a-timestamp", "malformed_exif_timestamp"),
    ],
)
def test_parse_exif_record_rejects_bad_timestamps(bad_ts: str, expected_prefix: str) -> None:
    parsed = parse_exif_record(_raw(dto=bad_ts), sha256="abc123")
    assert isinstance(parsed, RejectedPhoto)
    assert parsed.reason.startswith(expected_prefix)


@pytest.mark.parametrize(
    "lat,lon,expected_reason",
    [
        (None, -4.25, "missing_gps"),
        (55.86, None, "missing_gps"),
        (0.0, 0.0, "zero_island_gps"),
        (95.0, -4.25, "out_of_range_gps"),
        (55.86, 181.0, "out_of_range_gps"),
        (True, -4.25, "invalid_gps_type"),
        (float("nan"), -4.25, "non_finite_gps"),
    ],
)
def test_parse_exif_record_rejects_invalid_gps(lat: object, lon: object, expected_reason: str) -> None:
    parsed = parse_exif_record(_raw(lat=lat, lon=lon), sha256="abc123")
    assert isinstance(parsed, RejectedPhoto)
    assert parsed.reason == expected_reason


def test_build_day_split_sorts_by_timestamp_and_drops_cross_day_pair() -> None:
    def make_photo(name: str, ts: str, lat: float, lon: float) -> PhotoRecord:
        return PhotoRecord(
            file_path=f"/archive/{name}",
            filename=name,
            sha256="0" * 64,
            timestamp=datetime.strptime(ts, "%Y:%m:%d %H:%M:%S"),
            timestamp_raw=ts,
            timestamp_source="DateTimeOriginal",
            latitude=lat,
            longitude=lon,
            make="LGE",
            model="Nexus 5X",
        )

    # Deliberately out of filename order (731.jpg sits between 001.jpg and 002.jpg)
    # plus a dt=0 tie between 082.jpg and 083.jpg.
    records = [
        make_photo("002.jpg", "2019:03:19 10:10:00", 55.90, -4.20),
        make_photo("731.jpg", "2019:03:19 10:05:00", 55.88, -4.22),
        make_photo("001.jpg", "2019:03:19 10:00:00", 55.86, -4.25),
        make_photo("083.jpg", "2019:03:19 11:00:00", 56.00, -4.30),
        make_photo("082.jpg", "2019:03:19 11:00:00", 55.99, -4.30),
        make_photo("400.jpg", "2019:03:20 06:00:00", 57.47, -4.22),
        make_photo("401.jpg", "2019:03:20 06:10:00", 57.48, -4.10),
    ]

    day1_pairs, day2_pairs, dropped = build_day_split_pairs(records)

    assert [(p.photo_a_filename, p.photo_b_filename) for p in day1_pairs] == [
        ("001.jpg", "731.jpg"),
        ("731.jpg", "002.jpg"),
        ("002.jpg", "082.jpg"),
        ("082.jpg", "083.jpg"),
    ]
    assert day1_pairs[-1].delta_t_sec == 0.0
    assert [(p.photo_a_filename, p.photo_b_filename) for p in day2_pairs] == [
        ("400.jpg", "401.jpg"),
    ]
    assert dropped == [("083.jpg", "400.jpg")]


def test_haversine_distance_bands_and_dt_zero_scoring() -> None:
    # Glasgow to Edinburgh is ~67 km straight-line
    d_km = haversine_km(55.8642, -4.2518, 55.9533, -3.1883)
    assert 65.0 < d_km < 69.0

    assert classify_distance_band(0.0) == "<200m"
    assert classify_distance_band(0.199) == "<200m"
    assert classify_distance_band(0.2) == "200m-1km"
    assert classify_distance_band(0.999) == "200m-1km"
    assert classify_distance_band(1.0) == "1-5km"
    assert classify_distance_band(4.999) == "1-5km"
    assert classify_distance_band(5.0) == ">=5km"

    assert haversine_speed_kmh(10.0, 600.0) == pytest.approx(60.0)
    assert math.isinf(haversine_speed_kmh(1.47, 0.0))
    assert math.isinf(haversine_speed_kmh(1.47, -5.0))

    assert osrm_duration_ratio(600.0, 300.0) == pytest.approx(2.0)
    assert math.isinf(osrm_duration_ratio(120.0, 0.0))
