"""Synthetic unit tests for OSRM parsing, ExifTool perturbation guard, ROC/calibration, Rule Freeze, and plots."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from src.metrics import (
    RuleFreeze,
    build_rule_freeze,
    calibrate_threshold_at_max_fpr,
    check_falsification_condition,
    compute_roc_and_auc,
    evaluate_scored_dataset,
)
from src.perturb import (
    PERTURBATION_LEVELS,
    compute_perturbed_timestamp,
    create_perturbed_working_copy,
    read_datetime_original,
)
from src.plots import (
    plot_distance_strata_bars,
    plot_perturbation_sweep,
    plot_roc_comparison,
)
from src.scoring import parse_osrm_response, summarize_latency_ms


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


def test_compute_perturbed_timestamp_levels_and_min_clamp() -> None:
    spec = compute_perturbed_timestamp("2019:03:19 10:00:00", 600.0, "L3_50pct", 0.50)
    assert spec.perturbed_delta_t_sec == 300
    assert spec.new_photo_b_timestamp_raw == "2019:03:19 10:05:00"

    # Clamps to at least 1 second when original delta_t is tiny
    tiny = compute_perturbed_timestamp("2019:03:19 10:00:00", 2.0, "L6_10pct", 0.10)
    assert tiny.perturbed_delta_t_sec == 1
    assert tiny.new_photo_b_timestamp_raw == "2019:03:19 10:00:01"

    with pytest.raises(ValueError):
        compute_perturbed_timestamp("2019:03:19 10:00:00", 0.0, "L3_50pct", 0.50)


def test_create_perturbed_working_copy_blocks_archive_writes_and_rewrites_exif(tmp_path: Path) -> None:
    archive_dir = tmp_path / "archive"
    working_dir = tmp_path / "working"
    archive_dir.mkdir()

    src_jpg = archive_dir / "dummy.jpg"
    Image.new("RGB", (8, 8), color=(120, 120, 120)).save(src_jpg, format="JPEG")

    # Guard: refusing to write inside readonly_archive_root
    with pytest.raises(PermissionError):
        create_perturbed_working_copy(
            source_photo_b=src_jpg,
            working_dir=archive_dir / "nested",
            output_filename="bad.jpg",
            new_timestamp_raw="2019:03:19 10:05:00",
            readonly_archive_root=archive_dir,
        )

    # Real ExifTool write & readback on an isolated dummy JPEG
    out_jpg = create_perturbed_working_copy(
        source_photo_b=src_jpg,
        working_dir=working_dir,
        output_filename="pair0000_dummy.jpg",
        new_timestamp_raw="2019:03:19 10:05:00",
        readonly_archive_root=archive_dir,
    )
    assert out_jpg.is_file()
    assert read_datetime_original(out_jpg) == "2019:03:19 10:05:00"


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
            # Originals: OSRM ratio tightly around 0.95 (except micro-distance snapping noise),
            # Haversine speed more spread out due to varying road classes and detours.
            if band == "<200m" and i < 4:
                r_orig = 8.0 + rng.uniform(0, 3)
            else:
                r_orig = float(rng.normal(0.95, 0.12))
            v_orig = float(rng.normal(55.0, 18.0))
            if pair_id == 0:
                # Include one dt=0 -> +inf edge case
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


def test_calibration_rule_freeze_evaluation_and_plots(tmp_path: Path) -> None:
    df = _synthetic_scored_df()
    level_names = [name for name, _ in PERTURBATION_LEVELS]

    # Direct ROC check with +inf present
    _, _, _, auc = compute_roc_and_auc(df["label"].to_numpy(), df["r_osrm"].to_numpy())
    assert 0.5 < auc <= 1.0

    # Calibration enforces FPR <= 5%
    op = calibrate_threshold_at_max_fpr(
        df[df["label"] == 0]["r_osrm"].to_numpy(),
        df[df["label"] == 1]["r_osrm"].to_numpy(),
        slice_name="all",
        referee="osrm_duration_ratio",
        max_fpr=0.05,
    )
    assert op.calibration_fpr <= 0.05 + 1e-12

    # RuleFreeze save/load round-trip across all 3 main slices
    rf = build_rule_freeze(df, perturbation_levels=level_names, max_fpr=0.05)
    rf_path = tmp_path / "rule_freeze.json"
    rf.save(rf_path)
    loaded = RuleFreeze.load(rf_path)
    assert set(loaded.operating_points.keys()) == {"all", ">=200m", ">=1km"}
    assert loaded.get_threshold(">=1km", "osrm_duration_ratio") == pytest.approx(
        rf.get_threshold(">=1km", "osrm_duration_ratio")
    )

    summary_df = evaluate_scored_dataset(df, rule_freeze=loaded, levels=level_names)
    assert not summary_df.empty
    assert set(summary_df["slice"].unique()) == {"all", "<200m", "200m-1km", "1-5km", ">=5km", ">=200m", ">=1km"}

    falsification = check_falsification_condition(summary_df)
    assert falsification[">=1km"]["claim_supported"] is True

    # Plot rendering smoke tests on synthetic data
    p1 = plot_roc_comparison(df, ">=1km", "Synthetic ROC", tmp_path / "roc.png")
    p2 = plot_perturbation_sweep(summary_df, ">=1km", "auc", "AUC", "Synthetic AUC", tmp_path / "auc.png")
    p3 = plot_distance_strata_bars(summary_df, "all_levels", "Synthetic Strata", tmp_path / "strata.png")
    for p in (p1, p2, p3):
        assert p.is_file() and p.stat().st_size > 1000
