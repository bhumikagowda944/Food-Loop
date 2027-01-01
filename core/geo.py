"""Distance helpers for radius matching (FL-031).

Matching uses plain latitude and longitude columns, not a spatial extension. A query first narrows
candidates with a cheap bounding box (``bounding_box``), then the exact distance is checked with the
haversine formula (``distance_km``).

Example::

    box = bounding_box(org.latitude, org.longitude, 3)
    candidates = Organization.objects.filter(
        latitude__range=(box.min_lat, box.max_lat),
        longitude__range=(box.min_lng, box.max_lng),
    )
    nearby = [o for o in candidates if distance_km(org.latitude, org.longitude, o.latitude, o.longitude) <= 3]
"""

import math
from decimal import Decimal
from typing import NamedTuple

Number = float | int | Decimal

# Mean Earth radius in km. With this value 1 degree of latitude is about 111.195 km.
EARTH_RADIUS_KM = 6371.0088


class BoundingBox(NamedTuple):
    """A latitude and longitude rectangle in degrees."""

    min_lat: float
    max_lat: float
    min_lng: float
    max_lng: float


def _check_point(lat: float, lng: float) -> None:
    if not -90 <= lat <= 90:
        raise ValueError(f"Latitude must be between -90 and 90, got {lat}")
    if not -180 <= lng <= 180:
        raise ValueError(f"Longitude must be between -180 and 180, got {lng}")


def distance_km(lat1: Number, lng1: Number, lat2: Number, lng2: Number) -> float:
    """Return the great-circle distance in km between two points (haversine formula).

    Accepts ``float``, ``int`` or ``Decimal`` (Django ``DecimalField`` values). Raises ``ValueError``
    if a latitude or longitude is out of range.
    """
    lat1, lng1, lat2, lng2 = float(lat1), float(lng1), float(lat2), float(lng2)
    _check_point(lat1, lng1)
    _check_point(lat2, lng2)

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = phi2 - phi1
    d_lambda = math.radians(lng2 - lng1)

    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    # min() guards against a value like 1.0000000000000002 from floating point rounding
    c = 2 * math.asin(min(1.0, math.sqrt(a)))
    return EARTH_RADIUS_KM * c


def bounding_box(lat: Number, lng: Number, radius_km: Number) -> BoundingBox:
    """Return a rectangle that contains every point within ``radius_km`` of (lat, lng).

    Use it as a fast pre-filter, then check the exact distance with ``distance_km``. The box can be a
    little larger than the circle, never smaller. If the circle reaches a pole or crosses the 180th
    meridian, the longitude range is widened to the full -180 to 180 so no point is missed.
    """
    lat, lng, radius_km = float(lat), float(lng), float(radius_km)
    _check_point(lat, lng)
    if radius_km < 0:
        raise ValueError(f"Radius must not be negative, got {radius_km}")

    delta = radius_km / EARTH_RADIUS_KM  # angular radius in radians
    lat_r = math.radians(lat)
    min_lat = math.degrees(lat_r - delta)
    max_lat = math.degrees(lat_r + delta)

    # The circle includes a pole: every longitude is possible.
    if min_lat <= -90 or max_lat >= 90:
        return BoundingBox(max(min_lat, -90.0), min(max_lat, 90.0), -180.0, 180.0)

    d_lng = math.degrees(math.asin(math.sin(delta) / math.cos(lat_r)))
    min_lng, max_lng = lng - d_lng, lng + d_lng
    # The circle crosses the 180th meridian: one range cannot describe it, so use the full range.
    if min_lng < -180 or max_lng > 180:
        min_lng, max_lng = -180.0, 180.0
    return BoundingBox(min_lat, max_lat, min_lng, max_lng)


def round_distance_km(distance: Number, step: float = 0.5) -> float:
    """Round a distance to the nearest ``step`` km (default 0.5) for display before a claim is confirmed."""
    if step <= 0:
        raise ValueError("Step must be above 0")
    return math.floor(float(distance) / step + 0.5) * step
