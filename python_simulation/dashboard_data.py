"""
dashboard_data.py
=================
Writes simulation output to  dashboard/map_data.json  so the HTML
dashboard (dashboard/index.html) can read it with a simple fetch() call.

JSON structure:
{
  "summary": { "total": N, "thefts": N, "geofence_exits": N },
  "points": [
    {
      "timestamp": "...",
      "scenario": "...",
      "lat": 28.6139,
      "lon": 77.2090,
      "speed": 45.2,
      "inside": true,
      "stolen": false,
      "alert": "SAFE",
      "maps_url": "https://..."
    },
    ...
  ]
}
"""

import json
import os

DASHBOARD_DIR = os.path.join(os.path.dirname(__file__), "..", "dashboard")


class DashboardDataWriter:
    """
    Accumulates records during a run and writes the final JSON file.
    Call update() for each point, then finalise() at the end.
    Or call finalise(records) with a pre-built list.
    """

    def __init__(self):
        self._points = []
        os.makedirs(DASHBOARD_DIR, exist_ok=True)

    def update(self, record: dict):
        """Append one record (from DataLogger.log)."""
        self._points.append(self._to_point(record))

    def finalise(self, records: list = None):
        """
        Write map_data.json.
        If records is provided, replaces internal buffer.
        """
        if records is not None:
            self._points = [self._to_point(r) for r in records]

        total          = len(self._points)
        thefts         = sum(1 for p in self._points if p["stolen"])
        geofence_exits = sum(1 for p in self._points if not p["inside"])

        payload = {
            "summary": {
                "total":          total,
                "thefts":         thefts,
                "geofence_exits": geofence_exits,
                "safe":           total - thefts - geofence_exits,
            },
            "points": self._points,
        }
        out_path = os.path.join(DASHBOARD_DIR, "map_data.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        return out_path

    # ------------------------------------------------------------------

    @staticmethod
    def _to_point(r: dict) -> dict:
        return {
            "timestamp": str(r.get("timestamp", "")),
            "scenario":  str(r.get("scenario", "")),
            "lat":       float(r.get("latitude",  r.get("lat", 0))),
            "lon":       float(r.get("longitude", r.get("lon", 0))),
            "speed":     float(r.get("speed_kmph", 0)),
            "inside":    bool(r.get("inside_geofence", True)),
            "stolen":    bool(r.get("theft_detected", False)),
            "alert":     str(r.get("alert_type", "SAFE")),
            "maps_url":  str(r.get("maps_url", "")),
        }
