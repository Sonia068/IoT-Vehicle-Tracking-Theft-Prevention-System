"""
IoT Vehicle Tracking & Theft Prevention System
=================================================
Main entry point. Runs the full simulation pipeline:
  1. Generates GPS coordinates (normal / parked / stolen / geofence-exit)
  2. Checks geofence and theft logic
  3. Generates alerts
  4. Logs data to CSV
  5. Produces a PDF report
  6. Launches a local HTML dashboard

Usage:
    python main.py                  # default: interactive menu
    python main.py --scenario all   # run all scenarios silently
"""

import argparse
import sys
import os

# Make sure sub-packages are importable regardless of CWD
sys.path.insert(0, os.path.dirname(__file__))

from python_simulation.gps_simulator   import GPSSimulator
from python_simulation.geofence        import GeofenceEngine
from python_simulation.theft_detector  import TheftDetector
from python_simulation.alert_system    import AlertSystem
from python_simulation.logger          import DataLogger
from python_simulation.report_gen      import ReportGenerator
from python_simulation.dashboard_data  import DashboardDataWriter

SCENARIOS = ["normal", "parked", "stolen", "geofence_exit"]

BANNER = """
╔══════════════════════════════════════════════════════╗
║   IoT Vehicle Tracking & Theft Prevention System     ║
║   Virtual Simulation — No Hardware Required          ║
╚══════════════════════════════════════════════════════╝
"""

def run_scenario(name: str, verbose: bool = True) -> list:
    """Run one named scenario and return list of log records."""
    if verbose:
        print(f"\n{'='*55}")
        print(f"  Running Scenario: {name.upper()}")
        print(f"{'='*55}")

    simulator   = GPSSimulator(scenario=name)
    geofence    = GeofenceEngine(center_lat=28.6139, center_lon=77.2090, radius_km=0.5)
    detector    = TheftDetector()
    alert_sys   = AlertSystem()
    logger      = DataLogger(scenario=name)
    dash_writer = DashboardDataWriter()

    records = []
    for point in simulator.generate(steps=20):
        inside   = geofence.is_inside(point["lat"], point["lon"])
        stolen   = detector.check(point, inside)
        alerts   = alert_sys.evaluate(point, inside, stolen)
        record   = logger.log(point, inside, stolen, alerts)
        dash_writer.update(record)
        records.append(record)

        if verbose:
            status = "✅ SAFE" if not stolen and inside else "⚠️  ALERT"
            print(f"  [{record['timestamp']}] "
                  f"Lat={point['lat']:.5f}  Lon={point['lon']:.5f}  "
                  f"Speed={point['speed_kmph']:5.1f} km/h  {status}")
            for a in alerts:
                print(f"      🔔 {a}")

    logger.save_csv()
    if verbose:
        print(f"\n  ✔ CSV saved → data/{name}_log.csv")
    return records


def main():
    print(BANNER)
    parser = argparse.ArgumentParser(description="IoT Vehicle Tracking Simulation")
    parser.add_argument("--scenario", choices=SCENARIOS + ["all"], default=None)
    args = parser.parse_args()

    if args.scenario:
        chosen = SCENARIOS if args.scenario == "all" else [args.scenario]
    else:
        print("Select a scenario to simulate:")
        for i, s in enumerate(SCENARIOS, 1):
            print(f"  {i}. {s}")
        print("  5. Run ALL scenarios")
        try:
            choice = int(input("\nEnter number [1-5]: ").strip())
        except (ValueError, EOFError):
            choice = 5
        chosen = SCENARIOS if choice == 5 else [SCENARIOS[choice - 1]]

    all_records = []
    for scenario in chosen:
        records = run_scenario(scenario)
        all_records.extend(records)

    # Generate consolidated PDF report
    print("\n  Generating PDF report …")
    rg = ReportGenerator(all_records)
    pdf_path = rg.generate()
    print(f"  ✔ Report saved → {pdf_path}")

    # Write dashboard JSON
    dw = DashboardDataWriter()
    dw.finalise(all_records)
    print("  ✔ Dashboard data written → dashboard/map_data.json")

    print("\n  ✅ Simulation complete!")
    print("  Open  dashboard/index.html  in your browser to view the live map.\n")


if __name__ == "__main__":
    main()
