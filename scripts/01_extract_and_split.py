"""Stage 1: Read-only EXIF ingest, SHA-256 verification, Pilar 1 gate, and Day 1 / Day 2 split."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.exif_ingest import (
    build_day_split_pairs,
    ingest_archive,
    pairs_to_dataframe,
    photos_to_dataframe,
)
from src.scoring import DISTANCE_BANDS

DEFAULT_ARCHIVE_DIR = Path("/home/eds/Pictures/archive")
DEFAULT_OUTPUT_DIR = Path("outputs/tables")


def summarize_split(name: str, pairs_df) -> dict[str, object]:
    dt_pos = pairs_df[pairs_df["delta_t_sec"] > 0]
    band_counts = {band: int((dt_pos["distance_band"] == band).sum()) for band in DISTANCE_BANDS}
    return {
        "split": name,
        "total_pairs": int(len(pairs_df)),
        "dt_positive_pairs": int(len(dt_pos)),
        "dt_zero_pairs": int((pairs_df["delta_t_sec"] <= 0).sum()),
        "bands_dt_positive": band_counts,
        "ge_200m_dt_positive": int((dt_pos["d_haversine_km"] >= 0.2).sum()),
        "ge_1km_dt_positive": int((dt_pos["d_haversine_km"] >= 1.0).sum()),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 1: Extract EXIF (read-only) and split Day 1 vs Day 2.")
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE_DIR, help="Read-only DSTL archive path")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT_DIR, help="Output directory for CSV/JSON tables")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)

    accepted, rejected = ingest_archive(args.archive)
    day1_pairs, day2_pairs, dropped_cross_day = build_day_split_pairs(accepted)

    photos_df = photos_to_dataframe(accepted)
    day1_df = pairs_to_dataframe(day1_pairs)
    day2_df = pairs_to_dataframe(day2_pairs)

    photos_df.to_csv(args.out / "photos_manifest_sha256.csv", index=False)
    day1_df.to_csv(args.out / "day1_calibration_pairs.csv", index=False)
    day2_df.to_csv(args.out / "day2_test_pairs.csv", index=False)

    summary = {
        "archive_dir": str(args.archive),
        "total_accepted_pilar1": len(accepted),
        "total_rejected_pilar1": len(rejected),
        "rejected_details": [r.__dict__ for r in rejected],
        "dropped_cross_day_pairs": [f"{a} -> {b}" for a, b in dropped_cross_day],
        "day1_calibration": summarize_split("day1_calibration", day1_df),
        "day2_test": summarize_split("day2_test", day2_df),
    }
    summary_path = args.out / "stage1_ingest_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
