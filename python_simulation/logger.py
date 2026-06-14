"""
logger.py
=========
Records every GPS point (with geofence status, theft flag, and alert type)
to an in-memory list and writes it to a CSV file in data/.

CSV columns:
    timestamp, scenario, latitude, longitude, speed_kmph,
    inside_geofence, theft_detected, alert_type, maps_url
"""

import csv
import os


DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


class DataLogger:
    """
    One DataLogger instance per simulation scenario.

    Parameters
    ----------
    scenario : str — used to name the CSV file (e.g. 'stolen_log.csv')
    """

    FIELDNAMES = [
        "timestamp", "scenario", "latitude", "longitude",
        "speed_kmph", "inside_geofence", "theft_detected",
        "alert_type", "maps_url",
    ]

    def __init__(self, scenario: str = "default"):
        self.scenario = scenario
        self._records: list = []
        os.makedirs(DATA_DIR, exist_ok=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def log(
        self,
        point: dict,
        inside_geofence: bool,
        is_stolen: bool,
        alerts: list,
    ) -> dict:
        """
        Build a record dict, append to internal list, and return it.

        Parameters
        ----------
        point           : GPS dict from GPSSimulator
        inside_geofence : bool
        is_stolen       : bool
        alerts          : list[str] from AlertSystem
        """
        from python_simulation.alert_system import AlertSystem
        alert_sys  = AlertSystem()
        alert_type = alert_sys.alert_type(
            inside_geofence, is_stolen, point.get("speed_kmph", 0)
        )

        record = {
            "timestamp":       point["timestamp"],
            "scenario":        self.scenario,
            "latitude":        point["lat"],
            "longitude":       point["lon"],
            "speed_kmph":      point["speed_kmph"],
            "inside_geofence": inside_geofence,
            "theft_detected":  is_stolen,
            "alert_type":      alert_type,
            "maps_url":        point["maps_url"],
        }
        self._records.append(record)
        return record

    def save_csv(self):
        """Write all buffered records to data/<scenario>_log.csv."""
        path = os.path.join(DATA_DIR, f"{self.scenario}_log.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(self._records)
        return path

    @property
    def records(self) -> list:
        return list(self._records)
