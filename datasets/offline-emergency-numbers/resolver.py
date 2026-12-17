"""Zero-dependency offline emergency number resolver using ray-casting polygons."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Sequence

DEFAULT_DATASET_PATH = Path(__file__).with_name("emergency_numbers.json")
_EPSILON = 1e-12


def load_dataset(path: Path | str = DEFAULT_DATASET_PATH) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _point_on_segment(
    lat: float,
    lon: float,
    a_lat: float,
    a_lon: float,
    b_lat: float,
    b_lon: float,
) -> bool:
    cross = (lon - a_lon) * (b_lat - a_lat) - (lat - a_lat) * (b_lon - a_lon)
    if abs(cross) > _EPSILON:
        return False
    min_lat, max_lat = (a_lat, b_lat) if a_lat <= b_lat else (b_lat, a_lat)
    min_lon, max_lon = (a_lon, b_lon) if a_lon <= b_lon else (b_lon, a_lon)
    return (
        min_lat - _EPSILON <= lat <= max_lat + _EPSILON
        and min_lon - _EPSILON <= lon <= max_lon + _EPSILON
    )


def point_in_polygon(lat: float, lon: float, polygon: Sequence[Sequence[float]]) -> bool:
    """Return True when (lat, lon) lies inside or on an edge/vertex of a simple polygon.

    Uses bounding-box fast rejection, exact segment boundary checks, and standard
    horizontal ray casting on (lon = x, lat = y). Zero external dependencies.
    """
    n = len(polygon)
    if n < 3:
        return False

    min_lat = min(p[0] for p in polygon)
    max_lat = max(p[0] for p in polygon)
    min_lon = min(p[1] for p in polygon)
    max_lon = max(p[1] for p in polygon)
    if lat < min_lat - _EPSILON or lat > max_lat + _EPSILON or lon < min_lon - _EPSILON or lon > max_lon + _EPSILON:
        return False

    inside = False
    j = n - 1
    for i in range(n):
        yi, xi = polygon[i][0], polygon[i][1]
        yj, xj = polygon[j][0], polygon[j][1]
        if _point_on_segment(lat, lon, yi, xi, yj, xj):
            return True
        intersects = ((yi > lat) != (yj > lat)) and (
            lon < (xj - xi) * (lat - yi) / (yj - yi) + xi
        )
        if intersects:
            inside = not inside
        j = i
    return inside


def _get_fallback_region(data: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    regions: list[dict[str, Any]] = data.get("regions") or []
    if not regions:
        raise ValueError("Dataset contains no regions.")
    default_iso: str = data.get("defaultIsoCode", "INTL")
    fallback = next((r for r in regions if r["isoCode"] == default_iso), regions[-1])
    return regions, fallback


def resolve_by_coordinates(
    latitude: float,
    longitude: float,
    dataset: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Resolve an offline emergency record strictly from WGS84 (latitude, longitude).

    Falls back to the dataset's defaultIsoCode (typically INTL / 112) when coordinates
    are out of range, non-finite, or outside all mapped country polygons.
    """
    data = dataset if dataset is not None else load_dataset()
    regions, fallback = _get_fallback_region(data)

    if not (math.isfinite(latitude) and math.isfinite(longitude)):
        return fallback
    if not (-90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0):
        return fallback

    for region in regions:
        for polygon in region.get("geoPolygons", []):
            if point_in_polygon(latitude, longitude, polygon):
                return region
    return fallback


def resolve_by_iso(iso_code: str, dataset: dict[str, Any] | None = None) -> dict[str, Any]:
    """Resolve an emergency record by ISO-3166 alpha-2 code (case-insensitive)."""
    data = dataset if dataset is not None else load_dataset()
    regions, fallback = _get_fallback_region(data)
    code = iso_code.strip().upper()
    return next((r for r in regions if r["isoCode"] == code), fallback)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python3 resolver.py <latitude> <longitude>", file=sys.stderr)
        return 2
    try:
        lat = float(argv[1])
        lon = float(argv[2])
    except ValueError:
        print("Error: latitude and longitude must be finite decimal numbers.", file=sys.stderr)
        return 2

    region = resolve_by_coordinates(lat, lon)
    out = {
        "isoCode": region["isoCode"],
        "name": region["name"],
        "localizedName": region["localizedName"],
        "primary": region["primary"],
        "secondary": region["secondary"],
        "mountainRescueNote": region["mountainRescueNote"],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
