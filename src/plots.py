"""Publication-ready matplotlib plots for Bab IV (ROC curves, perturbation sweep, distance strata)."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.metrics import compute_roc_and_auc, filter_slice

plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "font.size": 10,
        "axes.grid": True,
        "grid.alpha": 0.3,
    }
)


def plot_roc_comparison(
    scored_df: pd.DataFrame,
    slice_name: str,
    title: str,
    output_path: Path,
) -> Path:
    """Plot overlaid ROC curves (OSRM Duration Ratio vs. Haversine Speed) for one slice."""
    sub = filter_slice(scored_df, slice_name)
    y_true = sub["label"].to_numpy()
    fpr_h, tpr_h, _, auc_h = compute_roc_and_auc(y_true, sub["v_haversine_kmh"].to_numpy())
    fpr_o, tpr_o, _, auc_o = compute_roc_and_auc(y_true, sub["r_osrm"].to_numpy())

    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    ax.plot(fpr_o, tpr_o, label=f"OSRM Duration Ratio (AUC = {auc_o:.4f})", linewidth=2.2, color="#1f77b4")
    ax.plot(fpr_h, tpr_h, label=f"Haversine Speed (AUC = {auc_h:.4f})", linewidth=2.0, linestyle="--", color="#d62728")
    ax.plot([0, 1], [0, 1], color="#888888", linestyle=":", linewidth=1.2, label="Random (AUC = 0.5000)")
    ax.axvline(0.05, color="#2ca02c", linestyle="-.", linewidth=1.1, alpha=0.75, label="Target FPR = 5%")

    ax.set_xlabel("False Positive Rate (False Alarm Rate)")
    ax.set_ylabel("True Positive Rate (Detection Rate)")
    ax.set_title(title)
    ax.set_xlim(-0.01, 1.01)
    ax.set_ylim(-0.01, 1.01)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)
    return output_path


def plot_perturbation_sweep(
    summary_df: pd.DataFrame,
    slice_name: str,
    metric: str,
    ylabel: str,
    title: str,
    output_path: Path,
) -> Path:
    """Plot AUC or TPR@FPR<=5% across the 6 perturbation difficulty levels (subtle -> extreme)."""
    sub = summary_df[(summary_df["slice"] == slice_name) & (summary_df["level"] != "all_levels")].copy()
    levels = sub["level"].tolist()
    col_osrm = f"{metric}_osrm"
    col_hav = f"{metric}_haversine"

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    x = range(len(levels))
    ax.plot(x, sub[col_osrm], marker="o", linewidth=2.2, color="#1f77b4", label="OSRM Duration Ratio")
    ax.plot(x, sub[col_hav], marker="s", linewidth=2.0, linestyle="--", color="#d62728", label="Haversine Speed")

    ax.set_xticks(list(x))
    ax.set_xticklabels(levels)
    ax.set_xlabel("Tingkat Gangguan ExifTool (Sisa Jeda Waktu: Halus → Ekstrem)")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_ylim(0.0, 1.05)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)
    return output_path


def plot_distance_strata_bars(
    summary_df: pd.DataFrame,
    level_scope: str,
    title: str,
    output_path: Path,
) -> Path:
    """Plot side-by-side AUC across transparent distance strata (<200m to >=5km)."""
    strata = ["<200m", "200m-1km", "1-5km", ">=5km", ">=200m", ">=1km"]
    sub = summary_df[(summary_df["level"] == level_scope) & (summary_df["slice"].isin(strata))].copy()
    sub["order"] = sub["slice"].apply(strata.index)
    sub = sub.sort_values("order")

    x = list(range(len(sub)))
    width = 0.36
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.bar([i - width / 2 for i in x], sub["auc_osrm"], width=width, color="#1f77b4", label="OSRM Duration Ratio")
    ax.bar([i + width / 2 for i in x], sub["auc_haversine"], width=width, color="#d62728", alpha=0.85, label="Haversine Speed")

    ax.set_xticks(x)
    ax.set_xticklabels(sub["slice"].tolist())
    ax.set_xlabel("Pita Jarak Garis Lurus (Distance Strata)")
    ax.set_ylabel("AUC")
    ax.set_title(title)
    ax.set_ylim(0.0, 1.08)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)
    return output_path
