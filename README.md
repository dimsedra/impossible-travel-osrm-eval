# impossible-travel-osrm-eval

Empirical evaluation harness comparing **OSRM road-route duration ratio** (`t_OSRM / Delta_t_EXIF`) against **Haversine straight-line speed** (`d_Haversine / Delta_t_EXIF`) for impossible travel detection in terrestrial image metadata forensics.

## Scope

- Read-only EXIF metadata extraction and evidence sufficiency gating (Pilar 1: valid `DateTimeOriginal` and GPS coordinates).
- Leakage-free Day 1 (calibration) vs. Day 2 (held-out test) split with Rule Freeze.
- Two-sweep evaluation: threshold sweep (ROC/AUC, FPR <= 5% calibration) across 6 uniform `ExifTool` timestamp perturbation levels (`75%`, `60%`, `50%`, `40%`, `25%`, `10%`) and distance-band reporting (`< 200 m`, `200 m–1 km`, `1–5 km`, `>= 5 km`).
- Practical cost benchmarking (OSRM latency, coverage, disk/RAM footprint).
