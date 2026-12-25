"""Deterministic ExifTool timestamp perturbation on isolated working copies (6 difficulty levels)."""

from __future__ import annotations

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
    """Compute the shortened DateTimeOriginal for photo_b (minimum 1 second after photo_a)."""
    if original_delta_t_sec <= 0.0:
        raise ValueError(f"Perturbation requires original_delta_t_sec > 0, got {original_delta_t_sec!r}")
    if not (0.0 < keep_ratio < 1.0):
        raise ValueError(f"keep_ratio must be in (0, 1), got {keep_ratio!r}")

    ts_a = datetime.strptime(photo_a_timestamp_raw.split(".", 1)[0], EXIF_TIMESTAMP_FORMAT)
    # Round to nearest whole second because EXIF DateTimeOriginal has 1-second resolution; clamp >= 1s.
    new_dt_sec = max(1, int(round(original_delta_t_sec * keep_ratio)))
    new_ts_b = ts_a + timedelta(seconds=new_dt_sec)
    return PerturbedPairSpec(
        level_name=level_name,
        keep_ratio=keep_ratio,
        original_delta_t_sec=original_delta_t_sec,
        perturbed_delta_t_sec=new_dt_sec,
        new_photo_b_timestamp_raw=new_ts_b.strftime(EXIF_TIMESTAMP_FORMAT),
    )


def create_perturbed_working_copy(
    source_photo_b: Path,
    working_dir: Path,
    output_filename: str,
    new_timestamp_raw: str,
    readonly_archive_root: Path | None = None,
) -> Path:
    """Copy source_photo_b into an isolated working_dir and rewrite DateTimeOriginal via ExifTool.

    Refuses to write inside readonly_archive_root to guarantee the master archive stays untouched.
    """
    working_dir.mkdir(parents=True, exist_ok=True)
    target_path = (working_dir / output_filename).resolve()

    if readonly_archive_root is not None:
        archive_resolved = readonly_archive_root.resolve()
        if target_path == archive_resolved or archive_resolved in target_path.parents:
            raise PermissionError(
                f"Refusing to write perturbed copy inside read-only archive: {target_path}"
            )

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
