"""Stage 4: Render publication-ready Bab IV figures from saved Day 2 CSV outputs."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.plots import (
    plot_distance_strata_bars,
    plot_perturbation_sweep,
    plot_roc_comparison,
)

DEFAULT_TABLES_DIR = Path("outputs/tables")
DEFAULT_FIGURES_DIR = Path("outputs/figures")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 4: Generate Bab IV plots from Day 2 results.")
    parser.add_argument("--tables-dir", type=Path, default=DEFAULT_TABLES_DIR)
    parser.add_argument("--figures-dir", type=Path, default=DEFAULT_FIGURES_DIR)
    args = parser.parse_args()

    scored_df = pd.read_csv(args.tables_dir / "day2_scored_pairs.csv")
    summary_df = pd.read_csv(args.tables_dir / "day2_test_summary.csv")

    generated: list[Path] = []
    for slice_name, slug, label in (
        ("all", "all", "Semua Pasangan (Termasuk < 200 m)"),
        (">=200m", "ge_200m", "Perjalanan Darat (>= 200 m)"),
        (">=1km", "ge_1km", "Perjalanan Darat (>= 1,0 km)"),
    ):
        generated.append(
            plot_roc_comparison(
                scored_df,
                slice_name=slice_name,
                title=f"Kurva ROC Hari 2 (Test Set) — {label}",
                output_path=args.figures_dir / f"roc_day2_{slug}.png",
            )
        )
        generated.append(
            plot_perturbation_sweep(
                summary_df,
                slice_name=slice_name,
                metric="auc",
                ylabel="AUC",
                title=f"AUC Lintas 6 Tingkat Gangguan (Hari 2) — {label}",
                output_path=args.figures_dir / f"auc_by_level_day2_{slug}.png",
            )
        )
        generated.append(
            plot_perturbation_sweep(
                summary_df,
                slice_name=slice_name,
                metric="tpr",
                ylabel="Detection Rate (TPR @ Batas Beku FPR <= 5%)",
                title=f"Detection Rate Lintas 6 Tingkat Gangguan (Hari 2) — {label}",
                output_path=args.figures_dir / f"tpr_by_level_day2_{slug}.png",
            )
        )

    generated.append(
        plot_distance_strata_bars(
            summary_df,
            level_scope="all_levels",
            title="Perbandingan AUC per Pita Jarak (Hari 2 — Gabungan 6 Tingkat Gangguan)",
            output_path=args.figures_dir / "auc_by_distance_strata_day2.png",
        )
    )

    for path in generated:
        print(f"Generated: {path}")


if __name__ == "__main__":
    main()
