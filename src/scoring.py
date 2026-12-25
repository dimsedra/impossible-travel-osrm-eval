"""Distance, local OSRM client, latency benchmarking, and impossible-travel scoring functions."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Any

import numpy as np
import requests

EARTH_RADIUS_KM = 6371.0

DISTANCE_BANDS = ("<200m", "200m-1km", "1-5km", ">=5km")
CALIBRATION_SLICES = ("all", ">=200m", ">=1km")
ALL_REPORTING_SLICES = ("all", "<200m", "200m-1km", "1-5km", ">=5km", ">=200m", ">=1km")


@dataclass(frozen=True)
class OsrmRouteResult:
    """Explicit outcome of a single OSRM routing query (never fabricates missing routes)."""

    ok: bool
    duration_sec: float | None
    distance_m: float | None
    latency_ms: float
    code: str
    error: str | None = None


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


def parse_osrm_response(payload: dict[str, Any], latency_ms: float) -> OsrmRouteResult:
    """Parse an OSRM /route/v1/driving JSON payload strictly without inventing fallback values."""
    code = str(payload.get("code", "Unknown"))
    routes = payload.get("routes")
    if code != "Ok" or not isinstance(routes, list) or len(routes) == 0:
        message = payload.get("message")
        return OsrmRouteResult(
            ok=False,
            duration_sec=None,
            distance_m=None,
            latency_ms=latency_ms,
            code=code,
            error=str(message) if message else f"OSRM returned code={code}",
        )

    first_route = routes[0]
    raw_duration = first_route.get("duration")
    raw_distance = first_route.get("distance")
    if raw_duration is None or raw_distance is None:
        return OsrmRouteResult(
            ok=False,
            duration_sec=None,
            distance_m=None,
            latency_ms=latency_ms,
            code="MalformedRoute",
            error="OSRM route is missing 'duration' or 'distance'",
        )

    duration = float(raw_duration)
    distance = float(raw_distance)
    if not (math.isfinite(duration) and math.isfinite(distance)) or duration < 0.0 or distance < 0.0:
        return OsrmRouteResult(
            ok=False,
            duration_sec=None,
            distance_m=None,
            latency_ms=latency_ms,
            code="InvalidValues",
            error=f"Invalid route numbers: duration={duration!r}, distance={distance!r}",
        )

    return OsrmRouteResult(
        ok=True,
        duration_sec=duration,
        distance_m=distance,
        latency_ms=latency_ms,
        code="Ok",
    )


class OsrmClient:
    """HTTP client for the local self-hosted Docker OSRM driving endpoint."""

    def __init__(self, base_url: str = "http://127.0.0.1:5000", timeout_sec: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec
        self._session = requests.Session()

    def route(self, lat1: float, lon1: float, lat2: float, lon2: float) -> OsrmRouteResult:
        """Query OSRM driving route between two coordinates and measure wall-clock latency (ms)."""
        # OSRM expects longitude,latitude order.
        url = (
            f"{self.base_url}/route/v1/driving/"
            f"{lon1:.7f},{lat1:.7f};{lon2:.7f},{lat2:.7f}"
        )
        params = {"overview": "false", "alternatives": "false", "steps": "false"}
        t0 = time.perf_counter()
        try:
            response = self._session.get(url, params=params, timeout=self.timeout_sec)
            latency_ms = (time.perf_counter() - t0) * 1000.0
            payload = response.json()
        except requests.RequestException as exc:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            return OsrmRouteResult(
                ok=False,
                duration_sec=None,
                distance_m=None,
                latency_ms=latency_ms,
                code="RequestError",
                error=str(exc),
            )
        except ValueError as exc:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            return OsrmRouteResult(
                ok=False,
                duration_sec=None,
                distance_m=None,
                latency_ms=latency_ms,
                code="InvalidJson",
                error=str(exc),
            )

        return parse_osrm_response(payload, latency_ms=latency_ms)

    def close(self) -> None:
        self._session.close()


def summarize_latency_ms(latencies_ms: list[float]) -> dict[str, float]:
    """Compute median, p95, mean, and total latency in milliseconds."""
    if not latencies_ms:
        return {"count": 0, "median_ms": 0.0, "p95_ms": 0.0, "mean_ms": 0.0, "total_ms": 0.0}
    arr = np.asarray(latencies_ms, dtype=float)
    return {
        "count": int(arr.size),
        "median_ms": float(np.median(arr)),
        "p95_ms": float(np.percentile(arr, 95)),
        "mean_ms": float(np.mean(arr)),
        "total_ms": float(np.sum(arr)),
    }
