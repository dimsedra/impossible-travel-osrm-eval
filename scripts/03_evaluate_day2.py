"""Stage 3: Sterile Day 2 held-out test evaluation using locked Rule Freeze thresholds."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from src.metrics import RuleFreeze, check_falsification_condition, evaluate_scored_dataset
from src.perturb import PERTURBATION_LEVELS
from src.pipeline import score_split_with_perturbations, verify_archive_sha256
from src.scoring import OsrmClient

DEFAULT_ARCHIVE_DIR = Path("/home/eds/Pictures/archive")
DEFAULT_TABLES_DIR = Path("outputs/tables")
DEFAULT_RULE_FREEZE_PATH = Path("outputs/rule_freeze.json")
DEFAULT_WORKING_DIR = Path("data/working/day2_test")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 3: Evaluate Day 2 held-out test set with frozen rules.")
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE_DIR)
    parser.add_argument("--tables-dir", type=Path, default=DEFAULT_TABLES_DIR)
    parser.add_argument("--rule-freeze", type=Path, default=DEFAULT_RULE_FREEZE_PATH)
    parser.add_argument("--working-dir", type=Path, default=DEFAULT_WORKING_DIR)
    parser.add_argument("--osrm-url", type=str, default="http://127.0.0.1:5000")
    parser.add_argument("--keep-working-copies", action="store_true")
    args = parser.parse_args()

    # Load frozen Day 1 thresholds strictly read-only — never re-calibrate on Day 2.
    rule_freeze = RuleFreeze.load(args.rule_freeze)
    day2_pairs = pd.read_csv(args.tables_dir / "day2_test_pairs.csv")

    client = OsrmClient(base_url=args.osrm_url)
    try:
        scored_df, cost_metrics = score_split_with_perturbations(
            pairs_df=day2_pairs,
            osrm_client=client,
            working_root=args.working_dir,
            readonly_archive_root=args.archive,
            levels=PERTURBATION_LEVELS,
            cleanup_working_copies=not args.keep_working_copies,
        )
    finally:
        client.close()

    if cost_metrics["osrm_failure_count"] > 0:
        raise RuntimeError(f"OSRM routing failed on Day 2 pairs: {cost_metrics['osrm_failures']}")

    level_names = [name for name, _ in PERTURBATION_LEVELS]
    summary_df = evaluate_scored_dataset(scored_df, rule_freeze=rule_freeze, levels=level_names)
    falsification = check_falsification_condition(summary_df, max_fpr=rule_freeze.max_fpr_target)
    sha_check = verify_archive_sha256(args.tables_dir / "photos_manifest_sha256.csv")
    if not sha_check["all_intact"]:
        raise RuntimeError(f"Master archive integrity violated: {sha_check['mismatches']}")

    scored_df.to_csv(args.tables_dir / "day2_scored_pairs.csv", index=False)
    summary_df.to_csv(args.tables_dir / "day2_test_summary.csv", index=False)
    report_path = args.tables_dir / "day2_falsification_and_cost.json"
    report_path.write_text(
        json.dumps(
            {
                "rule_freeze_source": str(args.rule_freeze),
                "falsification_check": falsification,
                "cost_metrics": cost_metrics,
                "sha256_integrity": sha_check,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"Day 2 evaluation complete. Report saved to: {report_path}")
    print(json.dumps(falsification, indent=2))


if __name__ == "__main__":
    main()
