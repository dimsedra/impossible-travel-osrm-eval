"""Synthetic unit & end-to-end tests for OSRM parsing, ExifTool batch perturbation, ROC/FPR-drift, Rule Freeze, pipeline, and plots."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from src.exif_ingest import compute_sha256
from src.metrics import (
    RuleFreeze,
    build_rule_freeze,
    calibrate_threshold_at_max_fpr,
    check_falsification_condition,
    compute_roc_and_auc,
    evaluate_scored_dataset,
    tpr_at_max_fpr_from_roc,
)
from src.perturb import (
    PERTURBATION_LEVELS,
    compute_perturbed_timestamp,
    create_perturbed_working_copy,
    read_datetime_original,
)
from src.pipeline import score_split_with_perturbations, verify_archive_sha256
from src.plots import (
    plot_distance_strata_bars,
    plot_perturbation_sweep,
    plot_roc_comparison,
)
from src.scoring import OsrmRouteResult, parse_osrm_response, summarize_latency_ms


def test_parse_osrm_response_handles_ok_and_failures() -> None:
    ok = parse_osrm_response(
        {"code": "Ok", "routes": [{"duration": 180.5, "distance": 4500.2}]},
        latency_ms=0.42,
    )
    assert ok.ok is True
    assert ok.duration_sec == pytest.approx(180.5)
    assert ok.distance_m == pytest.approx(4500.2)
    assert ok.latency_ms == pytest.approx(0.42)

    no_route = parse_osrm_response({"code": "NoRoute", "message": "Impossible route"}, latency_ms=0.3)
    assert no_route.ok is False
    assert no_route.duration_sec is None
    assert no_route.code == "NoRoute"

    malformed = parse_osrm_response({"code": "Ok", "routes": [{}]}, latency_ms=0.2)
    assert malformed.ok is False
    assert malformed.code == "MalformedRoute"

    stats = summarize_latency_ms([0.2, 0.4, 0.6, 0.8, 1.0])
    assert stats["median_ms"] == pytest.approx(0.6)
    assert stats["total_ms"] == pytest.approx(3.0)


def test_compute_perturbed_timestamp_levels_floor_and_min_clamp() -> None:
    spec = compute_perturbed_timestamp("2019:03:19 10:00:00", 600.0, "L3_50pct", 0.50)
    assert spec.perturbed_delta_t_sec == 300
    assert spec.new_photo_b_timestamp_raw == "2019:03:19 10:05:00"

    # Floor avoids Python banker's rounding: 2 * 0.75 = 1.5 -> 1s (actually shortened, not 2s!)
    two_sec = compute_perturbed_timestamp("2019:03:19 10:00:00", 2.0, "L1_75pct", 0.75)
    assert two_sec.perturbed_delta_t_sec == 1
    assert two_sec.new_photo_b_timestamp_raw == "2019:03:19 10:00:01"

    # Clamps to at least 1 second when original delta_t is 1s
    one_sec = compute_perturbed_timestamp("2019:03:19 10:00:00", 1.0, "L6_10pct", 0.10)
    assert one_sec.perturbed_delta_t_sec == 1
    assert one_sec.new_photo_b_timestamp_raw == "2019:03:19 10:00:01"

    with pytest.raises(ValueError):
        compute_perturbed_timestamp("2019:03:19 10:00:00", 0.0, "L3_50pct", 0.50)


def test_create_perturbed_working_copy_blocks_archive_writes_and_rewrites_exif(tmp_path: Path) -> None:
    archive_dir = tmp_path / "archive"
    working_dir = tmp_path / "working"
    archive_dir.mkdir()

    src_jpg = archive_dir / "dummy.jpg"
    Image.new("RGB", (8, 8), color=(120, 120, 120)).save(src_jpg, format="JPEG")

    with pytest.raises(PermissionError):
        create_perturbed_working_copy(
            source_photo_b=src_jpg,
            working_dir=archive_dir / "nested",
            output_filename="bad.jpg",
            new_timestamp_raw="2019:03:19 10:05:00",
            readonly_archive_root=archive_dir,
        )
    # Guard must fire before creating any directory inside the read-only archive.
    assert not (archive_dir / "nested").exists()

    out_jpg = create_perturbed_working_copy(
        source_photo_b=src_jpg,
        working_dir=working_dir,
        output_filename="pair0000_dummy.jpg",
        new_timestamp_raw="2019:03:19 10:05:00",
        readonly_archive_root=archive_dir,
    )
    assert out_jpg.is_file()
    assert read_datetime_original(out_jpg) == "2019:03:19 10:05:00"


def test_pipeline_end_to_end_with_stub_osrm_and_sha256_check(tmp_path: Path) -> None:
    archive_dir = tmp_path / "archive"
    working_dir = tmp_path / "working"
    archive_dir.mkdir()

    photo_paths = []
    manifest_rows = []
    for name in ("000.jpg", "001.jpg", "002.jpg"):
        p = archive_dir / name
        Image.new("RGB", (8, 8), color=(100, 140, 180)).save(p, format="JPEG")
        photo_paths.append(p)
        manifest_rows.append({"file_path": str(p), "sha256": compute_sha256(p)})

    manifest_csv = tmp_path / "manifest.csv"
    pd.DataFrame(manifest_rows).to_csv(manifest_csv, index=False)

    # Include one normal pair (dt=120s) and one dt=1s pair (unshortenable)
    pairs_df = pd.DataFrame(
        [
            {
                "split": "day1_calibration",
                "pair_index": 0,
                "day": "2019-03-19",
                "photo_a_filename": "000.jpg",
                "photo_a_path": str(photo_paths[0]),
                "photo_a_timestamp": "2019:03:19 10:00:00",
                "photo_a_lat": 55.8642,
                "photo_a_lon": -4.2518,
                "photo_b_filename": "001.jpg",
                "photo_b_path": str(photo_paths[1]),
                "photo_b_timestamp": "2019:03:19 10:02:00",
                "photo_b_lat": 55.8800,
                "photo_b_lon": -4.2300,
                "delta_t_sec": 120.0,
                "d_haversine_km": 2.22,
                "distance_band": "1-5km",
            },
            {
                "split": "day1_calibration",
                "pair_index": 1,
                "day": "2019-03-19",
                "photo_a_filename": "001.jpg",
                "photo_a_path": str(photo_paths[1]),
                "photo_a_timestamp": "2019:03:19 10:02:00",
                "photo_a_lat": 55.8800,
                "photo_a_lon": -4.2300,
                "photo_b_filename": "002.jpg",
                "photo_b_path": str(photo_paths[2]),
                "photo_b_timestamp": "2019:03:19 10:02:01",
                "photo_b_lat": 55.8801,
                "photo_b_lon": -4.2301,
                "delta_t_sec": 1.0,
                "d_haversine_km": 0.013,
                "distance_band": "<200m",
            },
        ]
    )

    class StubOsrmClient:
        def route(self, lat1: float, lon1: float, lat2: float, lon2: float) -> OsrmRouteResult:
            return OsrmRouteResult(ok=True, duration_sec=110.0, distance_m=2800.0, latency_ms=0.4, code="Ok")

    levels = (("L1_75pct", 0.75), ("L3_50pct", 0.50))
    scored_df, cost = score_split_with_perturbations(
        pairs_df=pairs_df,
        osrm_client=StubOsrmClient(),  # type: ignore[arg-type]
        working_root=working_dir,
        readonly_archive_root=archive_dir,
        levels=levels,
        cleanup_working_copies=True,
        verbose=False,
    )

    # 2 originals + 2 pairs * 2 levels = 6 rows
    assert len(scored_df) == 6
    assert cost["osrm_coverage_pct"] == pytest.approx(100.0)
    assert cost["osrm_failure_count"] == 0
    # Pair 1 has dt=1s -> counted transparently as unshortenable in both levels
    assert cost["unshortenable_dt1_pairs_by_level"] == {"L1_75pct": 1, "L3_50pct": 1}

    # Pair 0 at L3_50pct must have verified delta_t_sec == 60s
    p0_l3 = scored_df[(scored_df["pair_index"] == 0) & (scored_df["level"] == "L3_50pct")].iloc[0]
    assert p0_l3["delta_t_sec"] == pytest.approx(60.0)
    assert p0_l3["r_osrm"] == pytest.approx(110.0 / 60.0)

    # Cleanup removed working subdirectories, and master archive SHA-256 is 100% intact
    assert not (working_dir / "L1_75pct").exists()
    sha_result = verify_archive_sha256(manifest_csv)
    assert sha_result["all_intact"] is True
    assert sha_result["files_checked"] == 3


def _synthetic_scored_df() -> pd.DataFrame:
    """Create a synthetic scored dataset spanning all 4 distance bands and 6 perturbation levels."""
    rng = np.random.default_rng(42)
    rows = []
    band_specs = [
        ("<200m", 0.05, 25),
        ("200m-1km", 0.5, 20),
        ("1-5km", 2.5, 25),
        (">=5km", 8.0, 20),
    ]
    pair_id = 0
    for band, d_km, count in band_specs:
        for i in range(count):
            if band == "<200m" and i < 4:
                r_orig = 8.0 + rng.uniform(0, 3)
            else:
                r_orig = float(rng.normal(0.95, 0.12))
            v_orig = float(rng.normal(55.0, 18.0))
            if pair_id == 0:
                r_orig = math.inf
                v_orig = math.inf
            rows.append(
                {
                    "pair_index": pair_id,
                    "label": 0,
                    "level": "original",
                    "d_haversine_km": d_km,
                    "distance_band": band,
                    "v_haversine_kmh": max(1.0, v_orig),
                    "r_osrm": max(0.1, r_orig),
                }
            )
            for level_name, keep_ratio in PERTURBATION_LEVELS:
                factor = 1.0 / keep_ratio
                rows.append(
                    {
                        "pair_index": pair_id,
                        "label": 1,
                        "level": level_name,
                        "d_haversine_km": d_km,
                        "distance_band": band,
                        "v_haversine_kmh": max(1.0, v_orig) * factor if math.isfinite(v_orig) else math.inf,
                        "r_osrm": max(0.1, r_orig) * factor if math.isfinite(r_orig) else math.inf,
                    }
                )
            pair_id += 1
    return pd.DataFrame(rows)


def test_calibration_rule_freeze_evaluation_fpr_drift_and_plots(tmp_path: Path) -> None:
    df = _synthetic_scored_df()
    level_names = [name for name, _ in PERTURBATION_LEVELS]

    _, _, _, auc = compute_roc_and_auc(df["label"].to_numpy(), df["r_osrm"].to_numpy())
    assert 0.5 < auc <= 1.0
    matched_tpr = tpr_at_max_fpr_from_roc(df["label"].to_numpy(), df["r_osrm"].to_numpy(), max_fpr=0.05)
    assert 0.0 <= matched_tpr <= 1.0

    op = calibrate_threshold_at_max_fpr(
        df[df["label"] == 0]["r_osrm"].to_numpy(),
        df[df["label"] == 1]["r_osrm"].to_numpy(),
        slice_name="all",
        referee="osrm_duration_ratio",
        max_fpr=0.05,
    )
    assert op.calibration_fpr <= 0.05 + 1e-12

    rf = build_rule_freeze(df, perturbation_levels=level_names, max_fpr=0.05)
    rf_path = tmp_path / "rule_freeze.json"
    rf.save(rf_path)
    loaded = RuleFreeze.load(rf_path)
    assert set(loaded.operating_points.keys()) == {"all", ">=200m", ">=1km"}

    summary_df = evaluate_scored_dataset(df, rule_freeze=loaded, levels=level_names)
    assert not summary_df.empty
    assert "tpr_at_matched_fpr5_osrm" in summary_df.columns
    assert set(summary_df["slice"].unique()) == {"all", "<200m", "200m-1km", "1-5km", ">=5km", ">=200m", ">=1km"}

    falsification = check_falsification_condition(summary_df, max_fpr=0.05)
    assert falsification[">=1km"]["claim_supported"] is True
    assert set(falsification[">=1km"]["subtle_medium_levels"].keys()) == {
        "L1_75pct",
        "L2_60pct",
        "L3_50pct",
        "L4_40pct",
    }

    # Simulate Day 2 corridor FPR drift: OSRM frozen FPR jumps to 22% and frozen TPR looks high,
    # while matched-FPR5 TPR is actually worse than Haversine -> must NOT be marked supported!
    drifted = summary_df.copy()
    mask = (drifted["slice"] == ">=1km") & (drifted["level"] == "all_levels")
    drifted.loc[mask, "fpr_osrm"] = 0.22
    drifted.loc[mask, "tpr_osrm"] = 0.95
    drifted.loc[mask, "tpr_at_matched_fpr5_osrm"] = 0.40
    drifted.loc[mask, "tpr_at_matched_fpr5_haversine"] = 0.55
    drift_report = check_falsification_condition(drifted, max_fpr=0.05)[">=1km"]
    assert drift_report["frozen_osrm_fpr_drifted"] is True
    assert drift_report["frozen_tpr_valid_and_improved"] is False
    assert drift_report["matched_fpr5_tpr_claim_supported"] is False
    assert drift_report["claim_supported"] is False

    # Regression test: collinear ROC points at FPR == 0.05 must not be dropped by sklearn.
    # 40 negatives + 20 positives with operating points at (0.025, 0.25), (0.05, 0.50), (0.075, 0.75)
    y_collinear = np.array([0] * 40 + [1] * 20)
    s_collinear = np.array(
        [10.0] * 1 + [8.0] * 1 + [6.0] * 1 + [1.0] * 37
        + [10.0] * 5 + [8.0] * 5 + [6.0] * 5 + [1.0] * 5
    )
    assert tpr_at_max_fpr_from_roc(y_collinear, s_collinear, max_fpr=0.05) == pytest.approx(0.50)

    # Plot rendering smoke tests
    p1 = plot_roc_comparison(df, ">=1km", "Synthetic ROC", tmp_path / "roc.png")
    p2 = plot_perturbation_sweep(summary_df, ">=1km", "auc", "AUC", "Synthetic AUC", tmp_path / "auc.png")
    p3 = plot_distance_strata_bars(summary_df, "all_levels", "Synthetic Strata", tmp_path / "strata.png")
    for p in (p1, p2, p3):
        assert p.is_file() and p.stat().st_size > 1000
