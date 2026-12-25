# impossible-travel-osrm-eval

Standalone, audit-friendly Python evaluation harness comparing **OSRM road-route duration ratio** (`t_OSRM / Delta_t_EXIF`) against **Haversine straight-line speed** (`d_Haversine / Delta_t_EXIF`) for impossible travel detection in terrestrial image metadata forensics.

## Methodology & Design

- **Evidence Sufficiency Gate (Pilar 1):** Read-only EXIF extraction via `ExifTool` requiring valid `DateTimeOriginal` (or `CreateDate`/`DateTime`, never OS `fileDate` fallback) and valid non-zero WGS84 GPS coordinates, with SHA-256 integrity verification on the master archive.
- **Anti-Leakage Split (50/50 by Day & Corridor):** Chronological ordering strictly by `DateTimeOriginal` (filename tie-breaker only when `dt = 0`).
  - **Day 1 (`2019-03-19`, West/Highlands — 368 photos, 367 pairs):** Calibration / Dev set.
  - **Day 2 (`2019-03-20`, East/Coast — 368 photos, 367 pairs):** Sterile Held-Out Test set.
  - Cross-day overnight transition (`365.jpg -> 366.jpg`) is dropped.
- **Two-Sweep Protocol:**
  1. **Threshold Sweep & Rule Freeze:** Full ROC/AUC plus equal calibration on Day 1 at the strictest operating point achieving `FPR <= 5%` per main slice (`all`, `>=200m`, `>=1km`), frozen to `outputs/rule_freeze.json` before evaluating Day 2.
  2. **Perturbation Sweep (6 Uniform Levels):** Deterministic `ExifTool` `DateTimeOriginal` shortening (`75%`, `60%`, `50%`, `40%`, `25%`, `10%`, min `1 s`) on isolated working copies (`data/working/`) for 100% of intra-day `dt > 0` pairs (balanced `1:1` original vs. anomaly, GPS untouched).
- **Transparent Distance-Band Reporting:** Reports `all`, `<200m`, `200m-1km`, `1-5km`, `>=5km`, `>=200m`, and `>=1km`.
- **Practical Cost Benchmarking:** Records per-pair latency (`ms`: median, p95, total), OSRM route coverage/failures, and read-only SHA-256 verification.

## Project Layout

```text
impossible-travel-osrm-eval/
├── pyproject.toml                  # uv-managed Python 3.12 dependencies & pytest config
├── src/
│   ├── exif_ingest.py              # Read-only exiftool ingest, SHA-256, Pilar 1 gate, Day 1/2 split
│   ├── scoring.py                  # Haversine speed, local OSRM client, latency summary
│   ├── perturb.py                  # Isolated ExifTool 6-level timestamp perturbation
│   ├── pipeline.py                 # Shared scoring + perturbation + SHA-256 integrity runner
│   ├── metrics.py                  # scikit-learn ROC/AUC, FPR<=5% calibration, Rule Freeze, falsification check
│   └── plots.py                    # Publication-ready matplotlib charts
├── scripts/
│   ├── 01_extract_and_split.py     # Stage 1: Audit, SHA-256 manifest, Day 1 & Day 2 pair tables
│   ├── 02_calibrate_day1.py        # Stage 2: Day 1 calibration -> outputs/rule_freeze.json
│   ├── 03_evaluate_day2.py         # Stage 3: Sterile Day 2 test evaluation + cost benchmark
│   └── 04_generate_plots.py        # Stage 4: Render figures from Day 2 CSV outputs
├── tests/                          # Synthetic unit tests (pytest)
├── data/working/                   # Gitignored ephemeral ExifTool working copies
└── outputs/                        # Stage tables (.csv), rule_freeze.json, and figures (.png)
```

## Setup & Usage

Requires Python `>= 3.12`, [`uv`](https://docs.astral.sh/uv/), `exiftool`, and a local OSRM Docker endpoint (`http://127.0.0.1:5000`) for Stages 2–3.

```bash
# 1. Install dependencies
uv sync

# 2. Run synthetic unit tests (does not touch the master archive or run experiments)
uv run pytest -v

# 3. Stage 1: Read-only EXIF ingest, SHA-256 manifest, and Day 1 / Day 2 split
PYTHONPATH=. uv run python scripts/01_extract_and_split.py

# 4. Stage 2 (when ready for execution): Day 1 calibration -> outputs/rule_freeze.json
PYTHONPATH=. uv run python scripts/02_calibrate_day1.py

# 5. Stage 3 (after Rule Freeze): Sterile Day 2 held-out test evaluation
PYTHONPATH=. uv run python scripts/03_evaluate_day2.py

# 6. Stage 4: Generate figures from Day 2 outputs
PYTHONPATH=. uv run python scripts/04_generate_plots.py
```
