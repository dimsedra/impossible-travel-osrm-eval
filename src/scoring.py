"""Distance and impossible-travel scoring functions (Haversine baseline & OSRM duration ratio)."""

from __future__ import annotations

import math

EARTH_RADIUS_KM = 6371.0

DISTANCE_BANDS = ("<200m", "200m-1km", "1-5km", ">=5km")


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in kilometers between two WGS84 coordinates."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * math.asin(min(1.0, math.sqrt(a)))
    return EARTH_RADIUS_KM * c


def classify_distance_band(d_haversine_km: float) -> str:
    """Assign a pair to one of the four transparent distance strata."""
    if d_haversine_km < 0.0 or math.isnan(d_haversine_km):
        raise ValueError(f"Distance must be non-negative and finite, got {d_haversine_km!r}")
    if d_haversine_km < 0.2:
        return "<200m"
    if d_haversine_km < 1.0:
        return "200m-1km"
    if d_haversine_km < 5.0:
        return "1-5km"
    return ">=5km"


def haversine_speed_kmh(d_haversine_km: float, delta_t_sec: float) -> float:
    """Compute baseline Haversine straight-line speed (km/h); dt <= 0 yields +inf."""
    if delta_t_sec <= 0.0:
        return math.inf
    return d_haversine_km / (delta_t_sec / 3600.0)


def osrm_duration_ratio(osrm_duration_sec: float, delta_t_sec: float) -> float:
    """Compute proposed OSRM road-route duration ratio (t_OSRM / Delta_t_EXIF); dt <= 0 yields +inf."""
    if osrm_duration_sec < 0.0 or math.isnan(osrm_duration_sec):
        raise ValueError(f"OSRM duration must be non-negative and finite, got {osrm_duration_sec!r}")
    if delta_t_sec <= 0.0:
        return math.inf
    return osrm_duration_sec / delta_t_sec
