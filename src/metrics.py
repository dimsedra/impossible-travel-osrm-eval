"""ROC/AUC evaluation, FPR <= 5% calibration, Rule Freeze I/O, distance-band slicing, and falsification checks."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

from src.scoring import ALL_REPORTING_SLICES, CALIBRATION_SLICES

DEFAULT_MAX_FPR = 0.05
SUBTLE_MEDIUM_LEVELS = ("L1_75pct", "L2_60pct", "L3_50pct", "L4_40pct")


@dataclass(frozen=True)
class OperatingPoint:
    """Calibrated threshold for one referee on one distance slice (frozen from Day 1)."""

    slice_name: str
    referee: str
    threshold: float
    calibration_fpr: float
    calibration_tpr: float
    n_original: int
    n_anomaly: int


@dataclass(frozen=True)
class RuleFreeze:
    """Immutable Day 1 calibration artifact consumed verbatim during sterile Day 2 testing."""

    created_at_utc: str
    calibration_split: str
    max_fpr_target: float
    perturbation_levels: list[str]
    operating_points: dict[str, dict[str, dict[str, Any]]]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "RuleFreeze":
        if not path.is_file():
            raise FileNotFoundError(f"Rule Freeze file not found: {path}")
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            created_at_utc=raw["created_at_utc"],
            calibration_split=raw["calibration_split"],
            max_fpr_target=float(raw["max_fpr_target"]),
            perturbation_levels=list(raw["perturbation_levels"]),
            operating_points=raw["operating_points"],
        )

    def get_threshold(self, slice_name: str, referee: str) -> float:
        return float(self.operating_points[slice_name][referee]["threshold"])


def filter_slice(df: pd.DataFrame, slice_name: str) -> pd.DataFrame:
    """Filter a scored pairs DataFrame to one of the transparent reporting distance slices."""
    if slice_name == "all":
        return df
    if slice_name in ("<200m", "200m-1km", "1-5km", ">=5km"):
        return df[df["distance_band"] == slice_name]
    if slice_name == ">=200m":
        return df[df["d_haversine_km"] >= 0.2]
    if slice_name == ">=1km":
        return df[df["d_haversine_km"] >= 1.0]
    raise ValueError(f"Unknown slice_name: {slice_name!r}")


def _sanitize_scores_for_roc(scores: np.ndarray) -> np.ndarray:
    """Replace +inf with a finite sentinel strictly above max finite score so sklearn ROC works."""
    arr = np.asarray(scores, dtype=float)
    if np.any(np.isnan(arr)):
        raise ValueError("Scores contain NaN; routing failures must be handled before ROC computation")
    finite_mask = np.isfinite(arr)
    if not np.any(finite_mask):
        return np.ones_like(arr)
    max_finite = float(np.max(arr[finite_mask]))
    sentinel = max(1.0, max_finite) * 1e6
    return np.where(np.isposinf(arr), sentinel, arr)


def compute_roc_and_auc(y_true: np.ndarray, scores: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Compute ROC curve arrays (fpr, tpr, thresholds) and scalar AUC via scikit-learn."""
    y = np.asarray(y_true, dtype=int)
    if len(np.unique(y)) < 2:
        raise ValueError("ROC/AUC requires both original (0) and anomaly (1) classes")
    clean_scores = _sanitize_scores_for_roc(scores)
    # Keep all operating points (drop_intermediate=False) so collinear points at FPR == max_fpr are never dropped.
    fpr, tpr, thresholds = roc_curve(y, clean_scores, drop_intermediate=False)
    auc = float(roc_auc_score(y, clean_scores))
    return fpr, tpr, thresholds, auc


def tpr_at_max_fpr_from_roc(
    y_true: np.ndarray,
    scores: np.ndarray,
    max_fpr: float = DEFAULT_MAX_FPR,
) -> float:
    """Return the highest TPR achievable at FPR <= max_fpr directly from the ROC curve.

    This threshold-free matched-FPR metric complements the frozen Day 1 threshold so that
    cross-day corridor FPR drift cannot inflate one referee's apparent Detection Rate.
    """
    fpr, tpr, _, _ = compute_roc_and_auc(y_true, scores)
    valid = fpr <= max_fpr + 1e-12
    if not np.any(valid):
        return 0.0
    return float(np.max(tpr[valid]))


def calibrate_threshold_at_max_fpr(
    original_scores: np.ndarray,
    anomaly_scores: np.ndarray,
    slice_name: str,
    referee: str,
    max_fpr: float = DEFAULT_MAX_FPR,
) -> OperatingPoint:
    """Select the smallest original-distribution threshold `T` (flagging `score >= T`) with FPR <= max_fpr.

    Candidates are drawn exclusively from unique finite original scores (never from anomaly
    scores) to stay symmetric across referees and avoid overfitting `T` to Day 1 anomalies.
    """
    orig = np.asarray(original_scores, dtype=float)
    anom = np.asarray(anomaly_scores, dtype=float)
    if orig.size == 0 or anom.size == 0:
        raise ValueError(f"Cannot calibrate {referee} on empty slice {slice_name!r}")
    if np.any(np.isnan(orig)) or np.any(np.isnan(anom)):
        raise ValueError(f"NaN score encountered while calibrating {referee} on {slice_name!r}")

    finite_orig = orig[np.isfinite(orig)]
    candidates = sorted(set(finite_orig.tolist()))
    if finite_orig.size > 0:
        candidates.append(float(np.max(finite_orig)) + 1e-9)
    else:
        candidates.append(float("inf"))

    chosen_t = candidates[-1]
    chosen_fpr = float(np.mean(orig >= chosen_t))
    chosen_tpr = float(np.mean(anom >= chosen_t))

    for t in candidates:
        fpr = float(np.mean(orig >= t))
        if fpr <= max_fpr + 1e-12:
            chosen_t = float(t)
            chosen_fpr = fpr
            chosen_tpr = float(np.mean(anom >= chosen_t))
            break

    return OperatingPoint(
        slice_name=slice_name,
        referee=referee,
        threshold=chosen_t,
        calibration_fpr=chosen_fpr,
        calibration_tpr=chosen_tpr,
        n_original=int(orig.size),
        n_anomaly=int(anom.size),
    )


def evaluate_at_threshold(
    original_scores: np.ndarray,
    anomaly_scores: np.ndarray,
    threshold: float,
) -> dict[str, float]:
    """Apply a frozen threshold (`score >= threshold`) to compute actual FPR and TPR (Detection Rate)."""
    orig = np.asarray(original_scores, dtype=float)
    anom = np.asarray(anomaly_scores, dtype=float)
    return {
        "fpr": float(np.mean(orig >= threshold)),
        "tpr": float(np.mean(anom >= threshold)),
        "n_original": int(orig.size),
        "n_anomaly": int(anom.size),
    }


def build_rule_freeze(
    day1_scored_df: pd.DataFrame,
    perturbation_levels: list[str],
    max_fpr: float = DEFAULT_MAX_FPR,
) -> RuleFreeze:
    """Calibrate and freeze operating points per main slice (all, >=200m, >=1km) on Day 1 only."""
    operating_points: dict[str, dict[str, dict[str, Any]]] = {}

    for slice_name in CALIBRATION_SLICES:
        sub = filter_slice(day1_scored_df, slice_name)
        orig = sub[sub["label"] == 0]
        anom = sub[sub["label"] == 1]

        hav_op = calibrate_threshold_at_max_fpr(
            orig["v_haversine_kmh"].to_numpy(),
            anom["v_haversine_kmh"].to_numpy(),
            slice_name=slice_name,
            referee="haversine_kmh",
            max_fpr=max_fpr,
        )
        osrm_op = calibrate_threshold_at_max_fpr(
            orig["r_osrm"].to_numpy(),
            anom["r_osrm"].to_numpy(),
            slice_name=slice_name,
            referee="osrm_duration_ratio",
            max_fpr=max_fpr,
        )
        operating_points[slice_name] = {
            "haversine_kmh": asdict(hav_op),
            "osrm_duration_ratio": asdict(osrm_op),
        }

    return RuleFreeze(
        created_at_utc=datetime.now(timezone.utc).isoformat(),
        calibration_split="day1_calibration",
        max_fpr_target=max_fpr,
        perturbation_levels=list(perturbation_levels),
        operating_points=operating_points,
    )


def evaluate_scored_dataset(
    scored_df: pd.DataFrame,
    rule_freeze: RuleFreeze,
    levels: list[str],
) -> pd.DataFrame:
    """Compute ROC/AUC, matched low-FPR TPR, and frozen-threshold TPR/FPR across all slices & levels."""
    rows: list[dict[str, Any]] = []
    level_scopes = ["all_levels", *levels]
    max_fpr = rule_freeze.max_fpr_target

    for slice_name in ALL_REPORTING_SLICES:
        sub_slice = filter_slice(scored_df, slice_name)
        orig_slice = sub_slice[sub_slice["label"] == 0]
        if orig_slice.empty:
            continue

        # Map fine-grained strata to their matching frozen calibration slice.
        if slice_name in CALIBRATION_SLICES:
            cal_slice = slice_name
        elif slice_name == "<200m":
            cal_slice = "all"
        elif slice_name == "200m-1km":
            cal_slice = ">=200m"
        else:  # "1-5km" or ">=5km"
            cal_slice = ">=1km"

        hav_t = rule_freeze.get_threshold(cal_slice, "haversine_kmh")
        osrm_t = rule_freeze.get_threshold(cal_slice, "osrm_duration_ratio")

        for level_scope in level_scopes:
            if level_scope == "all_levels":
                anom_slice = sub_slice[sub_slice["label"] == 1]
            else:
                anom_slice = sub_slice[(sub_slice["label"] == 1) & (sub_slice["level"] == level_scope)]
            if anom_slice.empty:
                continue

            combined = pd.concat([orig_slice, anom_slice], ignore_index=True)
            y_true = combined["label"].to_numpy()
            hav_scores = combined["v_haversine_kmh"].to_numpy()
            osrm_scores = combined["r_osrm"].to_numpy()

            _, _, _, hav_auc = compute_roc_and_auc(y_true, hav_scores)
            _, _, _, osrm_auc = compute_roc_and_auc(y_true, osrm_scores)

            matched_tpr_hav = tpr_at_max_fpr_from_roc(y_true, hav_scores, max_fpr=max_fpr)
            matched_tpr_osrm = tpr_at_max_fpr_from_roc(y_true, osrm_scores, max_fpr=max_fpr)

            hav_op = evaluate_at_threshold(
                orig_slice["v_haversine_kmh"].to_numpy(),
                anom_slice["v_haversine_kmh"].to_numpy(),
                hav_t,
            )
            osrm_op = evaluate_at_threshold(
                orig_slice["r_osrm"].to_numpy(),
                anom_slice["r_osrm"].to_numpy(),
                osrm_t,
            )

            rows.append(
                {
                    "slice": slice_name,
                    "calibration_slice": cal_slice,
                    "level": level_scope,
                    "n_original": hav_op["n_original"],
                    "n_anomaly": hav_op["n_anomaly"],
                    "auc_haversine": hav_auc,
                    "auc_osrm": osrm_auc,
                    "delta_auc": osrm_auc - hav_auc,
                    "tpr_at_matched_fpr5_haversine": matched_tpr_hav,
                    "tpr_at_matched_fpr5_osrm": matched_tpr_osrm,
                    "delta_tpr_at_matched_fpr5": matched_tpr_osrm - matched_tpr_hav,
                    "threshold_haversine_kmh": hav_t,
                    "threshold_osrm_ratio": osrm_t,
                    "fpr_haversine": hav_op["fpr"],
                    "tpr_haversine": hav_op["tpr"],
                    "fpr_osrm": osrm_op["fpr"],
                    "tpr_osrm": osrm_op["tpr"],
                    "delta_tpr": osrm_op["tpr"] - hav_op["tpr"],
                }
            )

    return pd.DataFrame(rows)


def check_falsification_condition(
    day2_summary_df: pd.DataFrame,
    max_fpr: float = DEFAULT_MAX_FPR,
) -> dict[str, Any]:
    """Evaluate the pre-registered falsification condition on Day 2 without being fooled by FPR drift.

    Checks both AUC and matched low-FPR TPR (`tpr_at_matched_fpr5`) on `all_levels` as well as
    subtle-to-medium levels (L1-L4), while explicitly reporting frozen Day 1 threshold FPR drift.
    """
    report: dict[str, Any] = {}
    for slice_name in CALIBRATION_SLICES:
        row_df = day2_summary_df[
            (day2_summary_df["slice"] == slice_name) & (day2_summary_df["level"] == "all_levels")
        ]
        if row_df.empty:
            continue
        row = row_df.iloc[0]

        auc_improved = bool(row["auc_osrm"] > row["auc_haversine"])
        matched_tpr_improved = bool(
            row["tpr_at_matched_fpr5_osrm"] > row["tpr_at_matched_fpr5_haversine"]
        )
        frozen_osrm_fpr_drifted = bool(row["fpr_osrm"] > max_fpr + 1e-12)
        frozen_hav_fpr_drifted = bool(row["fpr_haversine"] > max_fpr + 1e-12)
        frozen_tpr_valid_and_improved = bool(
            (not frozen_osrm_fpr_drifted) and (row["tpr_osrm"] > row["tpr_haversine"])
        )

        # Evaluate subtle-to-medium perturbation levels (L1-L4) individually
        subtle_medium: dict[str, dict[str, Any]] = {}
        for lvl in SUBTLE_MEDIUM_LEVELS:
            lvl_df = day2_summary_df[
                (day2_summary_df["slice"] == slice_name) & (day2_summary_df["level"] == lvl)
            ]
            if lvl_df.empty:
                continue
            lr = lvl_df.iloc[0]
            subtle_medium[lvl] = {
                "auc_haversine": float(lr["auc_haversine"]),
                "auc_osrm": float(lr["auc_osrm"]),
                "delta_auc": float(lr["delta_auc"]),
                "tpr_at_matched_fpr5_haversine": float(lr["tpr_at_matched_fpr5_haversine"]),
                "tpr_at_matched_fpr5_osrm": float(lr["tpr_at_matched_fpr5_osrm"]),
                "delta_tpr_at_matched_fpr5": float(lr["delta_tpr_at_matched_fpr5"]),
                "osrm_beats_haversine_auc": bool(lr["auc_osrm"] > lr["auc_haversine"]),
                "osrm_beats_haversine_matched_fpr5": bool(
                    lr["tpr_at_matched_fpr5_osrm"] > lr["tpr_at_matched_fpr5_haversine"]
                ),
            }

        report[slice_name] = {
            "auc_haversine": float(row["auc_haversine"]),
            "auc_osrm": float(row["auc_osrm"]),
            "delta_auc": float(row["delta_auc"]),
            "tpr_at_matched_fpr5_haversine": float(row["tpr_at_matched_fpr5_haversine"]),
            "tpr_at_matched_fpr5_osrm": float(row["tpr_at_matched_fpr5_osrm"]),
            "delta_tpr_at_matched_fpr5": float(row["delta_tpr_at_matched_fpr5"]),
            "frozen_fpr_haversine": float(row["fpr_haversine"]),
            "frozen_tpr_haversine": float(row["tpr_haversine"]),
            "frozen_fpr_osrm": float(row["fpr_osrm"]),
            "frozen_tpr_osrm": float(row["tpr_osrm"]),
            "frozen_osrm_fpr_drifted": frozen_osrm_fpr_drifted,
            "frozen_haversine_fpr_drifted": frozen_hav_fpr_drifted,
            "frozen_tpr_valid_and_improved": frozen_tpr_valid_and_improved,
            "auc_claim_supported": auc_improved,
            "matched_fpr5_tpr_claim_supported": matched_tpr_improved,
            "claim_supported": auc_improved and matched_tpr_improved,
            "subtle_medium_levels": subtle_medium,
        }
    return report
