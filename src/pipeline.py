"""Shared scoring and ExifTool perturbation runner used identically by Day 1 and Day 2 stages."""

from __future__ import annotations

import shutil
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.exif_ingest import EXIF_TIMESTAMP_FORMAT, compute_sha256
from src.perturb import (
    PERTURBATION_LEVELS,
    batch_create_perturbed_working_copies,
    batch_read_datetime_original,
    compute_perturbed_timestamp,
)
from src.scoring import (
    OsrmClient,
    haversine_km,
    haversine_speed_kmh,
    osrm_duration_ratio,
    summarize_latency_ms,
)


def verify_archive_sha256(manifest_csv: Path) -> dict[str, Any]:
    """Re-hash every file listed in Stage 1 manifest to prove 0 bits changed in the master archive."""
    manifest = pd.read_csv(manifest_csv)
    mismatches: list[str] = []
    for row in manifest.itertuples(index=False):
        current = compute_sha256(Path(row.file_path))
        if current != row.sha256:
            mismatches.append(str(row.file_path))
    return {
        "files_checked": int(len(manifest)),
        "mismatches": mismatches,
        "all_intact": len(mismatches) == 0,
    }


def score_split_with_perturbations(
    pairs_df: pd.DataFrame,
    osrm_client: OsrmClient,
    working_root: Path,
    readonly_archive_root: Path,
    levels: tuple[tuple[str, float], ...] = PERTURBATION_LEVELS,
    cleanup_working_copies: bool = True,
    verbose: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Score original pairs and all 6 ExifTool perturbation levels for one split (Day 1 or Day 2).

    Road geometry is unchanged by timestamp perturbation, so each unique pair is queried once
    against local OSRM while recording exact per-pair latency and coverage. Every perturbed pair
    is physically materialized via batched ExifTool in `working_root` and read back with a strict
    equality assertion to prove the edit landed.
    """
    haversine_latencies_ms: list[float] = []
    osrm_latencies_ms: list[float] = []
    osrm_success = 0
    osrm_failures: list[dict[str, Any]] = []

    base_rows: list[dict[str, Any]] = []
    for row in pairs_df.itertuples(index=False):
        t0 = time.perf_counter()
        d_km = haversine_km(row.photo_a_lat, row.photo_a_lon, row.photo_b_lat, row.photo_b_lon)
        v_hav = haversine_speed_kmh(d_km, float(row.delta_t_sec))
        haversine_latencies_ms.append((time.perf_counter() - t0) * 1000.0)

        route = osrm_client.route(row.photo_a_lat, row.photo_a_lon, row.photo_b_lat, row.photo_b_lon)
        osrm_latencies_ms.append(route.latency_ms)
        if route.ok and route.duration_sec is not None and route.distance_m is not None:
            osrm_success += 1
            r_osrm = osrm_duration_ratio(route.duration_sec, float(row.delta_t_sec))
        else:
            osrm_failures.append(
                {
                    "pair_index": int(row.pair_index),
                    "photo_a": row.photo_a_filename,
                    "photo_b": row.photo_b_filename,
                    "code": route.code,
                    "error": route.error,
                }
            )
            r_osrm = float("nan")

        base_rows.append(
            {
                "split": row.split,
                "pair_index": int(row.pair_index),
                "day": row.day,
                "photo_a_filename": row.photo_a_filename,
                "photo_b_filename": row.photo_b_filename,
                "photo_a_timestamp": row.photo_a_timestamp,
                "photo_b_timestamp": row.photo_b_timestamp,
                "photo_b_path": row.photo_b_path,
                "label": 0,
                "level": "original",
                "keep_ratio": 1.0,
                "delta_t_sec": float(row.delta_t_sec),
                "d_haversine_km": d_km,
                "distance_band": row.distance_band,
                "osrm_ok": route.ok,
                "osrm_duration_sec": route.duration_sec,
                "osrm_distance_m": route.distance_m,
                "v_haversine_kmh": v_hav,
                "r_osrm": r_osrm,
            }
        )

    scored_rows: list[dict[str, Any]] = [
        {k: v for k, v in r.items() if k != "photo_b_path"} for r in base_rows
    ]

    perturbable_bases = [b for b in base_rows if b["delta_t_sec"] > 0.0]
    unshortenable_counts_by_level: dict[str, int] = {}

    # Generate 1:1 mechanical ExifTool perturbations for all intra-day pairs with delta_t > 0.
    for level_name, keep_ratio in levels:
        level_dir = working_root / level_name
        batch_items: list[tuple[Path, str, str]] = []
        specs = []
        for base in perturbable_bases:
            spec = compute_perturbed_timestamp(
                photo_a_timestamp_raw=base["photo_a_timestamp"],
                original_delta_t_sec=base["delta_t_sec"],
                level_name=level_name,
                keep_ratio=keep_ratio,
            )
            out_name = f"pair{base['pair_index']:04d}_{base['photo_b_filename']}"
            batch_items.append((Path(base["photo_b_path"]), out_name, spec.new_photo_b_timestamp_raw))
            specs.append((base, spec))

        written_paths = batch_create_perturbed_working_copies(
            items=batch_items,
            working_dir=level_dir,
            readonly_archive_root=readonly_archive_root,
        )
        readback_map = batch_read_datetime_original(written_paths)

        unshortenable = 0
        for (base, spec), written_path in zip(specs, written_paths):
            verified_ts_b_raw = readback_map.get(written_path.resolve())
            if verified_ts_b_raw != spec.new_photo_b_timestamp_raw:
                raise RuntimeError(
                    f"ExifTool readback mismatch on {written_path}: "
                    f"expected {spec.new_photo_b_timestamp_raw!r}, got {verified_ts_b_raw!r}"
                )

            ts_a = datetime.strptime(base["photo_a_timestamp"].split(".", 1)[0], EXIF_TIMESTAMP_FORMAT)
            ts_b = datetime.strptime(verified_ts_b_raw.split(".", 1)[0], EXIF_TIMESTAMP_FORMAT)
            actual_dt_sec = (ts_b - ts_a).total_seconds()
            if actual_dt_sec >= base["delta_t_sec"]:
                unshortenable += 1

            v_hav_p = haversine_speed_kmh(base["d_haversine_km"], actual_dt_sec)
            if base["osrm_ok"] and base["osrm_duration_sec"] is not None:
                r_osrm_p = osrm_duration_ratio(base["osrm_duration_sec"], actual_dt_sec)
            else:
                r_osrm_p = float("nan")

            scored_rows.append(
                {
                    "split": base["split"],
                    "pair_index": base["pair_index"],
                    "day": base["day"],
                    "photo_a_filename": base["photo_a_filename"],
                    "photo_b_filename": base["photo_b_filename"],
                    "photo_a_timestamp": base["photo_a_timestamp"],
                    "photo_b_timestamp": verified_ts_b_raw,
                    "label": 1,
                    "level": level_name,
                    "keep_ratio": keep_ratio,
                    "delta_t_sec": actual_dt_sec,
                    "d_haversine_km": base["d_haversine_km"],
                    "distance_band": base["distance_band"],
                    "osrm_ok": base["osrm_ok"],
                    "osrm_duration_sec": base["osrm_duration_sec"],
                    "osrm_distance_m": base["osrm_distance_m"],
                    "v_haversine_kmh": v_hav_p,
                    "r_osrm": r_osrm_p,
                }
            )

        unshortenable_counts_by_level[level_name] = unshortenable
        if verbose:
            print(
                f"[{level_name}] {len(specs)} pairs perturbed & verified "
                f"(unshortenable dt==1s: {unshortenable})"
            )

        if cleanup_working_copies and level_dir.exists():
            shutil.rmtree(level_dir)

    n_pairs = len(base_rows)
    cost_metrics = {
        "n_unique_pairs": n_pairs,
        "osrm_coverage_pct": (100.0 * osrm_success / n_pairs) if n_pairs else 0.0,
        "osrm_failure_count": len(osrm_failures),
        "osrm_failures": osrm_failures,
        "unshortenable_dt1_pairs_by_level": unshortenable_counts_by_level,
        "haversine_latency": summarize_latency_ms(haversine_latencies_ms),
        "osrm_latency": summarize_latency_ms(osrm_latencies_ms),
    }
    return pd.DataFrame(scored_rows), cost_metrics
