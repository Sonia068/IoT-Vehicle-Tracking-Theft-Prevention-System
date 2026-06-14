"""
alert_system.py
===============
Generates human-readable alert messages based on the current vehicle state.

In a real deployment the alerts would be sent via:
  - MQTT publish to a broker (Mosquitto / HiveMQ)
  - Twilio SMS / WhatsApp API
  - Telegram Bot API
  - Email (smtplib)

Here we return a list of alert strings that the caller can log, print, or
forward to any of the above channels.
"""

import datetime


class AlertSystem:
    """
    Stateless alert evaluator — call evaluate() on every GPS point.
    """

    # Alert type constants (used as keys in reports)
    ALERT_THEFT        = "THEFT_DETECTED"
    ALERT_GEOFENCE_EXIT = "GEOFENCE_EXIT"
    ALERT_HIGH_SPEED   = "HIGH_SPEED"
    ALERT_SAFE         = "SAFE"

    HIGH_SPEED_THRESHOLD_KMPH = 80.0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def evaluate(self, point: dict, inside_geofence: bool, is_stolen: bool) -> list:
        """
        Return a list of alert strings for this GPS point.
        Empty list means no alert (vehicle safe).

        Parameters
        ----------
        point           : GPS data dict
        inside_geofence : bool
        is_stolen       : bool from TheftDetector
        """
        alerts = []
        speed  = point.get("speed_kmph", 0)
        ts     = point.get("timestamp", str(datetime.datetime.now()))
        lat    = point.get("lat", 0)
        lon    = point.get("lon", 0)
        url    = point.get("maps_url", "")

        if is_stolen:
            alerts.append(
                f"🚨 [{ts}] {self.ALERT_THEFT}: Vehicle moved unauthorised! "
                f"Location: {lat},{lon}  →  {url}"
            )

        if not inside_geofence and not is_stolen:
            alerts.append(
                f"⚠️  [{ts}] {self.ALERT_GEOFENCE_EXIT}: Vehicle exited safe zone. "
                f"Location: {lat},{lon}"
            )

        if speed > self.HIGH_SPEED_THRESHOLD_KMPH:
            alerts.append(
                f"🏎️  [{ts}] {self.ALERT_HIGH_SPEED}: Speed {speed:.1f} km/h detected!"
            )

        return alerts

    def alert_type(self, inside_geofence: bool, is_stolen: bool, speed: float) -> str:
        """Return a single short alert-type label for CSV logging."""
        if is_stolen:
            return self.ALERT_THEFT
        if not inside_geofence:
            return self.ALERT_GEOFENCE_EXIT
        if speed > self.HIGH_SPEED_THRESHOLD_KMPH:
            return self.ALERT_HIGH_SPEED
        return self.ALERT_SAFE
