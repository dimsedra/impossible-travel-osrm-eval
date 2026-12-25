"""Stage 2: Day 1 calibration (6 ExifTool perturbation levels, ROC/AUC, FPR <= 5%) -> Rule Freeze."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from src.metrics import DEFAULT_MAX_FPR, build_rule_freeze, evaluate_scored_dataset
from src.perturb import PERTURBATION_LEVELS
from src.pipeline import score_split_with_perturbations, verify_archive_sha256
from src.scoring import OsrmClient

DEFAULT_ARCHIVE_DIR = Path("/home/eds/Pictures/archive")
DEFAULT_TABLES_DIR = Path("outputs/tables")
DEFAULT_RULE_FREEZE_PATH = Path("outputs/rule_freeze.json")
DEFAULT_WORKING_DIR = Path("data/working/day1_calibration")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 2: Calibrate on Day 1 and write Rule Freeze.")
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE_DIR)
    parser.add_argument("--tables-dir", type=Path, default=DEFAULT_TABLES_DIR)
    parser.add_argument("--rule-freeze-out", type=Path, default=DEFAULT_RULE_FREEZE_PATH)
    parser.add_argument("--working-dir", type=Path, default=DEFAULT_WORKING_DIR)
    parser.add_argument("--osrm-url", type=str, default="http://127.0.0.1:5000")
    parser.add_argument("--max-fpr", type=float, default=DEFAULT_MAX_FPR)
    parser.add_argument("--keep-working-copies", action="store_true")
    args = parser.parse_args()

    day1_pairs = pd.read_csv(args.tables_dir / "day1_calibration_pairs.csv")
    client = OsrmClient(base_url=args.osrm_url)
    try:
        scored_df, cost_metrics = score_split_with_perturbations(
            pairs_df=day1_pairs,
            osrm_client=client,
            working_root=args.working_dir,
            readonly_archive_root=args.archive,
            levels=PERTURBATION_LEVELS,
            cleanup_working_copies=not args.keep_working_copies,
        )
    finally:
        client.close()

    if cost_metrics["osrm_failure_count"] > 0:
        raise RuntimeError(f"OSRM routing failed on Day 1 pairs: {cost_metrics['osrm_failures']}")

    level_names = [name for name, _ in PERTURBATION_LEVELS]
    rule_freeze = build_rule_freeze(scored_df, perturbation_levels=level_names, max_fpr=args.max_fpr)
    rule_freeze.save(args.rule_freeze_out)

    summary_df = evaluate_scored_dataset(scored_df, rule_freeze=rule_freeze, levels=level_names)
    sha_check = verify_archive_sha256(args.tables_dir / "photos_manifest_sha256.csv")
    if not sha_check["all_intact"]:
        raise RuntimeError(f"Master archive integrity violated: {sha_check['mismatches']}")

    scored_df.to_csv(args.tables_dir / "day1_scored_pairs.csv", index=False)
    summary_df.to_csv(args.tables_dir / "day1_calibration_summary.csv", index=False)
    (args.tables_dir / "day1_cost_and_integrity.json").write_text(
        json.dumps({"cost_metrics": cost_metrics, "sha256_integrity": sha_check}, indent=2),
        encoding="utf-8",
    )

    print(f"Rule Freeze saved to: {args.rule_freeze_out}")
    print(json.dumps(rule_freeze.operating_points, indent=2))


if __name__ == "__main__":
    main()
