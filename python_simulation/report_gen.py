"""
report_gen.py
=============
Generates a PDF Location History Report from the simulation records.

Libraries used:
    fpdf2  (pip install fpdf2)

Output: reports/vehicle_tracking_report.pdf
"""

import os
import datetime

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")


class ReportGenerator:
    """
    Accepts a flat list of record dicts (all scenarios combined) and
    writes a formatted PDF report.

    Parameters
    ----------
    records : list[dict]  — from DataLogger.records
    """

    def __init__(self, records: list):
        self.records = records
        os.makedirs(REPORTS_DIR, exist_ok=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self) -> str:
        """Build the PDF and return its file path."""
        try:
            from fpdf import FPDF
        except ImportError:
            return self._fallback_txt()

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # ---- Cover / Title ----
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_fill_color(33, 64, 154)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 14, "IoT Vehicle Tracking & Theft Prevention System", new_x="LMARGIN", new_y="NEXT", fill=True, align="C")

        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 8, f"Location History Report -- Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                 new_x="LMARGIN", new_y="NEXT", align="C")
        pdf.ln(4)

        # ---- Summary box ----
        theft_count    = sum(1 for r in self.records if r.get("theft_detected"))
        geofence_exits = sum(1 for r in self.records if not r.get("inside_geofence"))
        total          = len(self.records)

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "Summary", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"  Total GPS Points Logged : {total}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 6, f"  Theft Events Detected   : {theft_count}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 6, f"  Geofence Exits           : {geofence_exits}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

        # ---- Table header ----
        headers = ["Timestamp", "Scenario", "Lat", "Lon", "Speed", "Inside", "Alert"]
        widths  = [38, 25, 22, 22, 16, 14, 28]
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_fill_color(200, 210, 240)

        for h, w in zip(headers, widths):
            pdf.cell(w, 7, h, border=1, fill=True, align="C")
        pdf.ln()

        # ---- Table rows ----
        pdf.set_font("Helvetica", "", 7)
        for r in self.records:
            row_data = [
                str(r.get("timestamp", ""))[:19],
                str(r.get("scenario", "")),
                f"{r.get('latitude',0):.5f}",
                f"{r.get('longitude',0):.5f}",
                f"{r.get('speed_kmph',0):.1f}",
                "Y" if r.get("inside_geofence") else "N",
                str(r.get("alert_type", ""))[:18],
            ]
            # Highlight theft rows
            if r.get("theft_detected"):
                pdf.set_fill_color(255, 200, 200)
                fill = True
            elif not r.get("inside_geofence"):
                pdf.set_fill_color(255, 240, 180)
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True

            for val, w in zip(row_data, widths):
                pdf.cell(w, 6, val, border=1, fill=fill, align="C")
            pdf.ln()

        # ---- Footer note ----
        pdf.ln(5)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 6, "Red = Theft detected   |   Yellow = Outside geofence   |   White = Safe",
                 new_x="LMARGIN", new_y="NEXT", align="C")

        out_path = os.path.join(REPORTS_DIR, "vehicle_tracking_report.pdf")
        pdf.output(out_path)
        return out_path

    # ------------------------------------------------------------------
    # Fallback: plain text report if fpdf2 not installed
    # ------------------------------------------------------------------

    def _fallback_txt(self) -> str:
        lines = ["IoT Vehicle Tracking Report", "=" * 60]
        lines.append(f"Generated: {datetime.datetime.now()}")
        lines.append(f"Total records: {len(self.records)}\n")
        lines.append(f"{'Timestamp':<22} {'Scenario':<15} {'Lat':>10} {'Lon':>10} "
                     f"{'Speed':>7} {'Inside':>7} {'Alert':<20}")
        lines.append("-" * 95)
        for r in self.records:
            lines.append(
                f"{str(r.get('timestamp','')):<22} "
                f"{str(r.get('scenario','')):<15} "
                f"{r.get('latitude',0):>10.5f} "
                f"{r.get('longitude',0):>10.5f} "
                f"{r.get('speed_kmph',0):>7.1f} "
                f"{'Y' if r.get('inside_geofence') else 'N':>7} "
                f"{str(r.get('alert_type','')):<20}"
            )
        out_path = os.path.join(REPORTS_DIR, "vehicle_tracking_report.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return out_path
