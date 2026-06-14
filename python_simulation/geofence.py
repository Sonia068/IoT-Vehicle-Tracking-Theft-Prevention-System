"""
geofence.py
===========
Checks whether a GPS coordinate lies inside a circular geofence.

Uses the Haversine formula for accurate great-circle distance on a sphere,
which handles the curvature of the Earth correctly — important for IoT
projects where the radius may be just a few hundred metres.
"""

import math


class GeofenceEngine:
    """
    Circular geofence centred on a lat/lon point.

    Parameters
    ----------
    center_lat : float  — latitude of the centre point (degrees)
    center_lon : float  — longitude of the centre point (degrees)
    radius_km  : float  — geofence radius in kilometres (default 0.5 km)
    """

    EARTH_RADIUS_KM = 6371.0

    def __init__(self, center_lat: float, center_lon: float, radius_km: float = 0.5):
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.radius_km  = radius_km

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def is_inside(self, lat: float, lon: float) -> bool:
        """Return True if (lat, lon) is within the geofence radius."""
        return self.distance_km(lat, lon) <= self.radius_km

    def distance_km(self, lat: float, lon: float) -> float:
        """Return the great-circle distance (km) from centre to point."""
        return self._haversine(self.center_lat, self.center_lon, lat, lon)

    def status(self, lat: float, lon: float) -> str:
        """Human-readable status string."""
        d = self.distance_km(lat, lon)
        inside = d <= self.radius_km
        label = "INSIDE" if inside else "OUTSIDE"
        return f"{label} geofence  ({d:.3f} km from centre)"

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _haversine(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Haversine formula — accurate spherical distance in km."""
        r  = self.EARTH_RADIUS_KM
        p  = math.pi / 180           # degrees → radians

        dlat = (lat2 - lat1) * p
        dlon = (lon2 - lon1) * p
        a    = (math.sin(dlat / 2) ** 2 +
                math.cos(lat1 * p) * math.cos(lat2 * p) *
                math.sin(dlon / 2) ** 2)
        return 2 * r * math.asin(math.sqrt(a))
