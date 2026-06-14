"""
gps_simulator.py
================
Simulates GPS coordinate streams for four scenarios:

  normal        — vehicle driving normally inside safe zone
  parked        — vehicle stationary (speed ≈ 0)
  stolen        — vehicle moving fast outside safe zone
  geofence_exit — vehicle starts inside then drifts outside

All coordinates are centred on New Delhi (Connaught Place) by default.
"""

import math
import random
import datetime

# Base location: Connaught Place, New Delhi
BASE_LAT = 28.6139
BASE_LON = 77.2090

# 1 degree latitude  ≈ 111 km
# 1 degree longitude ≈ 111 km * cos(lat) ≈ 97 km at Delhi
DEG_PER_KM_LAT = 1 / 111.0
DEG_PER_KM_LON = 1 / 97.0


class GPSSimulator:
    """
    Generates a sequence of GPS data points for a given scenario.

    Parameters
    ----------
    scenario : str
        One of 'normal', 'parked', 'stolen', 'geofence_exit'
    seed : int, optional
        Random seed for reproducibility
    """

    def __init__(self, scenario: str = "normal", seed: int = 42):
        self.scenario = scenario
        random.seed(seed)
        self._start_time = datetime.datetime.now()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self, steps: int = 20):
        """Yield `steps` GPS data-point dictionaries."""
        generator_fn = {
            "normal":        self._normal,
            "parked":        self._parked,
            "stolen":        self._stolen,
            "geofence_exit": self._geofence_exit,
        }.get(self.scenario, self._normal)

        yield from generator_fn(steps)

    # ------------------------------------------------------------------
    # Private scenario generators
    # ------------------------------------------------------------------

    def _normal(self, steps: int):
        """Smooth movement within 0.3 km radius of base."""
        lat, lon = BASE_LAT, BASE_LON
        for i in range(steps):
            lat += random.uniform(-0.0005, 0.0005)
            lon += random.uniform(-0.0005, 0.0005)
            speed = random.uniform(20, 50)
            yield self._point(lat, lon, speed, i)

    def _parked(self, steps: int):
        """Vehicle stationary with tiny GPS jitter."""
        lat, lon = BASE_LAT + 0.001, BASE_LON + 0.001
        for i in range(steps):
            lat += random.uniform(-0.00005, 0.00005)   # micro jitter
            lon += random.uniform(-0.00005, 0.00005)
            speed = random.uniform(0, 1)
            yield self._point(lat, lon, speed, i)

    def _stolen(self, steps: int):
        """Vehicle accelerates and moves far outside the base zone."""
        # Start near base, then move 1–3 km away fast
        lat, lon = BASE_LAT, BASE_LON
        for i in range(steps):
            lat += random.uniform(0.001, 0.003)        # heading north-east
            lon += random.uniform(0.001, 0.003)
            speed = random.uniform(60, 100)            # fast
            yield self._point(lat, lon, speed, i)

    def _geofence_exit(self, steps: int):
        """Vehicle starts safe, gradually drifts outside the 0.5 km fence."""
        lat, lon = BASE_LAT, BASE_LON
        for i in range(steps):
            drift = i * 0.0004                         # progressive drift
            lat += drift + random.uniform(-0.0001, 0.0001)
            lon += drift + random.uniform(-0.0001, 0.0001)
            speed = random.uniform(30, 60)
            yield self._point(lat, lon, speed, i)

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    def _point(self, lat: float, lon: float, speed: float, step: int) -> dict:
        ts = self._start_time + datetime.timedelta(seconds=step * 10)
        return {
            "lat":       round(lat, 6),
            "lon":       round(lon, 6),
            "speed_kmph": round(speed, 2),
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "scenario":  self.scenario,
            "maps_url":  f"https://www.google.com/maps?q={lat:.6f},{lon:.6f}",
        }
