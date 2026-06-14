"""
theft_detector.py
=================
Determines whether the current GPS reading indicates a theft event.

Rules (all configurable via constructor):
  1. Vehicle is OUTSIDE the geofence  AND  speed > speed_threshold_kmph
  2. Speed spikes by more than spike_factor × previous speed (sudden acceleration)
  3. Consecutive outside-geofence points >= consecutive_outside_limit

Any one rule being True marks the point as a theft event.
"""


class TheftDetector:
    """
    Stateful theft-detection engine.  Must be instantiated once per run
    so it can track state across consecutive GPS points.

    Parameters
    ----------
    speed_threshold_kmph   : float — minimum speed to flag outside-geofence (default 10 km/h)
    spike_factor           : float — speed-spike multiplier (default 3×)
    consecutive_limit      : int   — consecutive outside readings before alarm (default 2)
    """

    def __init__(
        self,
        speed_threshold_kmph: float = 10.0,
        spike_factor: float = 3.0,
        consecutive_limit: int = 2,
    ):
        self.speed_threshold      = speed_threshold_kmph
        self.spike_factor         = spike_factor
        self.consecutive_limit    = consecutive_limit

        # Internal state
        self._prev_speed: float   = 0.0
        self._outside_count: int  = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def check(self, point: dict, inside_geofence: bool) -> bool:
        """
        Evaluate a single GPS point.

        Parameters
        ----------
        point           : dict with keys 'speed_kmph', 'lat', 'lon', etc.
        inside_geofence : bool from GeofenceEngine.is_inside()

        Returns
        -------
        bool — True if theft is detected
        """
        speed = point.get("speed_kmph", 0)
        stolen = False

        # Rule 1: Outside + moving
        if not inside_geofence and speed > self.speed_threshold:
            stolen = True

        # Rule 2: Sudden speed spike
        if self._prev_speed > 1 and speed > self._prev_speed * self.spike_factor:
            stolen = True

        # Rule 3: Consecutive outside readings
        if not inside_geofence:
            self._outside_count += 1
            if self._outside_count >= self.consecutive_limit:
                stolen = True
        else:
            self._outside_count = 0  # reset counter when back inside

        self._prev_speed = speed
        return stolen

    def reset(self):
        """Reset internal state for a new simulation run."""
        self._prev_speed   = 0.0
        self._outside_count = 0
