"""Deterministic ExifTool timestamp perturbation on isolated working copies (6 difficulty levels)."""

from __future__ import annotations

import csv
import json
import math
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from src.exif_ingest import EXIF_TIMESTAMP_FORMAT

# Six uniform, anti-cherry-picking remaining-duration ratios (subtle -> extreme).
PERTURBATION_LEVELS: tuple[tuple[str, float], ...] = (
    ("L1_75pct", 0.75),
    ("L2_60pct", 0.60),
    ("L3_50pct", 0.50),
    ("L4_40pct", 0.40),
    ("L5_25pct", 0.25),
    ("L6_10pct", 0.10),
)


@dataclass(frozen=True)
class PerturbedPairSpec:
    """Computed target timestamp for one isolated perturbed pair."""

    level_name: str
    keep_ratio: float
    original_delta_t_sec: float
    perturbed_delta_t_sec: int
    new_photo_b_timestamp_raw: str


def compute_perturbed_timestamp(
    photo_a_timestamp_raw: str,
    original_delta_t_sec: float,
    level_name: str,
    keep_ratio: float,
) -> PerturbedPairSpec:
    """Compute the shortened DateTimeOriginal for photo_b (minimum 1 second after photo_a).

    Uses floor() rather than banker's rounding so dt=2s at 75% (1.5s) actually shortens to 1s.
    """
    if original_delta_t_sec <= 0.0:
        raise ValueError(f"Perturbation requires original_delta_t_sec > 0, got {original_delta_t_sec!r}")
    if not (0.0 < keep_ratio < 1.0):
        raise ValueError(f"keep_ratio must be in (0, 1), got {keep_ratio!r}")

    ts_a = datetime.strptime(photo_a_timestamp_raw.split(".", 1)[0], EXIF_TIMESTAMP_FORMAT)
    new_dt_sec = max(1, math.floor(original_delta_t_sec * keep_ratio))
    new_ts_b = ts_a + timedelta(seconds=new_dt_sec)
    return PerturbedPairSpec(
        level_name=level_name,
        keep_ratio=keep_ratio,
        original_delta_t_sec=original_delta_t_sec,
        perturbed_delta_t_sec=new_dt_sec,
        new_photo_b_timestamp_raw=new_ts_b.strftime(EXIF_TIMESTAMP_FORMAT),
    )


def _assert_outside_readonly_archive(target_path: Path, readonly_archive_root: Path | None) -> None:
    if readonly_archive_root is None:
        return
    archive_resolved = readonly_archive_root.resolve()
    resolved = target_path.resolve()
    if resolved == archive_resolved or archive_resolved in resolved.parents:
        raise PermissionError(
            f"Refusing to write perturbed copy inside read-only archive: {resolved}"
        )


def create_perturbed_working_copy(
    source_photo_b: Path,
    working_dir: Path,
    output_filename: str,
    new_timestamp_raw: str,
    readonly_archive_root: Path | None = None,
) -> Path:
    """Copy source_photo_b into an isolated working_dir and rewrite DateTimeOriginal via ExifTool."""
    target_path = (working_dir / output_filename).resolve()
    _assert_outside_readonly_archive(working_dir, readonly_archive_root)
    _assert_outside_readonly_archive(target_path, readonly_archive_root)
    working_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(source_photo_b, target_path)

    cmd = [
        "exiftool",
        "-overwrite_original",
        f"-DateTimeOriginal={new_timestamp_raw}",
        str(target_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(
            f"exiftool perturbation failed on {target_path} (exit {result.returncode}): "
            f"{result.stderr.strip()}"
        )
    return target_path


def batch_create_perturbed_working_copies(
    items: list[tuple[Path, str, str]],
    working_dir: Path,
    readonly_archive_root: Path | None = None,
) -> list[Path]:
    """Copy a level's target images into working_dir and rewrite DateTimeOriginal in one ExifTool call.

    Each item is (source_photo_b, output_filename, new_timestamp_raw).
    """
    _assert_outside_readonly_archive(working_dir, readonly_archive_root)
    for _, output_filename, _ in items:
        _assert_outside_readonly_archive(working_dir / output_filename, readonly_archive_root)
    working_dir.mkdir(parents=True, exist_ok=True)
    if not items:
        return []

    target_paths: list[Path] = []
    manifest_csv = working_dir / "_exiftool_updates.csv"
    with manifest_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["SourceFile", "DateTimeOriginal"])
        for source_photo_b, output_filename, new_timestamp_raw in items:
            target_path = (working_dir / output_filename).resolve()
            _assert_outside_readonly_archive(target_path, readonly_archive_root)
            shutil.copy2(source_photo_b, target_path)
            target_paths.append(target_path)
            writer.writerow([str(target_path), new_timestamp_raw])

    cmd = [
        "exiftool",
        "-overwrite_original",
        f"-csv={manifest_csv}",
        *[str(p) for p in target_paths],
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    manifest_csv.unlink(missing_ok=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"exiftool batch perturbation failed in {working_dir} (exit {result.returncode}): "
            f"{result.stderr.strip()}"
        )
    return target_paths


def read_datetime_original(photo_path: Path) -> str:
    """Read back DateTimeOriginal from a single image via ExifTool to verify the edit landed."""
    cmd = ["exiftool", "-s3", "-DateTimeOriginal", str(photo_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"exiftool readback failed on {photo_path}: {result.stderr.strip()}")
    value = result.stdout.strip()
    if not value:
        raise ValueError(f"Missing DateTimeOriginal after ExifTool write on {photo_path}")
    return value


def batch_read_datetime_original(photo_paths: list[Path]) -> dict[Path, str]:
    """Read back DateTimeOriginal for all files in a single ExifTool JSON invocation."""
    if not photo_paths:
        return {}
    cmd = ["exiftool", "-j", "-DateTimeOriginal", *[str(p) for p in photo_paths]]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"exiftool batch readback failed (exit {result.returncode}): {result.stderr.strip()}")
    records = json.loads(result.stdout)
    out: dict[Path, str] = {}
    for rec in records:
        src = Path(rec["SourceFile"]).resolve()
        val = str(rec.get("DateTimeOriginal", "")).strip()
        if not val:
            raise ValueError(f"Missing DateTimeOriginal after ExifTool write on {src}")
        out[src] = val
    return out
