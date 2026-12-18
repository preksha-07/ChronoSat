"""
Idempotent Seeding Utility for ChronoSat Engineering Investigation History.

Populates:
  - 30 distinct historical engineering experiments (10 Normal, 10 Warning, 10 Abnormal)
  - 3 named demonstration experiments:
      1. Normal Reference Demo
      2. Thermal Warning Demo
      3. Critical Condition Demo

Uses the existing SimulationEngine, analytical material calculations, rule-based
health monitoring, Isolation Forest ML detector, and SQLAlchemy ORM models.
Does NOT alter formulas, thresholds, ML algorithm, or UI.
"""

import argparse
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from .database import Base, SessionLocal, engine, ensure_schema_columns
from .models import AlertRecord, SavedExperiment, SensorReading, SimulationRun
from .simulation.engine import get_or_create_thresholds, simulation_engine


SEED_TAG = "[Synthetic Demonstration Data]"


def _build_seed_specs() -> List[Dict[str, Any]]:
    # Panel geometry & materials are fixed across all records per specification:
    # 300 x 200 x 15 mm, Al 6061-T6 (1 mm skins), Al 5052-H39 core (13 mm)
    normal_specs = [
        {"name": "Hist-N01 Ambient Checkout", "amb": 20.0, "pt": 24.0, "f": 450.0, "vib": 0.75, "freq": 35.0, "mt": 24.2, "mv": 0.76, "md": 0.065},
        {"name": "Hist-N02 Low-Flux Eclipse", "amb": 18.0, "pt": 14.0, "f": 600.0, "vib": 0.90, "freq": 38.0, "mt": 13.8, "mv": 0.91, "md": 0.072},
        {"name": "Hist-N03 Nominal Sunlit Phase", "amb": 20.0, "pt": 34.0, "f": 850.0, "vib": 1.15, "freq": 42.0, "mt": 34.4, "mv": 1.18, "md": 0.148},
        {"name": "Hist-N04 Avionics Idle Load", "amb": 21.0, "pt": 31.0, "f": 520.0, "vib": 1.05, "freq": 40.0, "mt": 31.2, "mv": 1.04, "md": 0.120},
        {"name": "Hist-N05 Reaction Wheel Cruise", "amb": 20.0, "pt": 29.0, "f": 1000.0, "vib": 1.45, "freq": 48.0, "mt": 29.3, "mv": 1.48, "md": 0.132},
        {"name": "Hist-N06 Steady Payload Transmit", "amb": 22.0, "pt": 41.0, "f": 1150.0, "vib": 1.30, "freq": 44.0, "mt": 41.5, "mv": 1.33, "md": 0.195},
        {"name": "Hist-N07 Mid-Orbit Equilibrium", "amb": 19.0, "pt": 27.0, "f": 700.0, "vib": 0.85, "freq": 36.0, "mt": 27.1, "mv": 0.86, "md": 0.096},
        {"name": "Hist-N08 Bus Axial Preload Check", "amb": 20.0, "pt": 26.0, "f": 1500.0, "vib": 1.25, "freq": 45.0, "mt": 26.2, "mv": 1.27, "md": 0.105},
        {"name": "Hist-N09 Moderate Warm Cycle", "amb": 20.0, "pt": 44.0, "f": 920.0, "vib": 1.65, "freq": 50.0, "mt": 44.2, "mv": 1.68, "md": 0.242},
        {"name": "Hist-N10 Cool Bus Transition", "amb": 20.0, "pt": 18.0, "f": 640.0, "vib": 1.10, "freq": 41.0, "mt": 18.1, "mv": 1.12, "md": 0.068},
    ]

    warning_specs = [
        {"name": "Hist-W01 Elevated Solar Heating", "amb": 20.0, "pt": 68.0, "f": 900.0, "vib": 1.80, "freq": 44.0, "mt": 68.4, "mv": 1.84, "md": 0.435},
        {"name": "Hist-W02 Thermal Soak Onset", "amb": 22.0, "pt": 74.0, "f": 1100.0, "vib": 2.10, "freq": 46.0, "mt": 74.3, "mv": 2.12, "md": 0.485},
        {"name": "Hist-W03 High-Duty Payload Heat", "amb": 20.0, "pt": 82.0, "f": 1350.0, "vib": 2.45, "freq": 52.0, "mt": 82.6, "mv": 2.48, "md": 0.562},
        {"name": "Hist-W04 Cold Eclipse Excursion", "amb": 20.0, "pt": -24.0, "f": 780.0, "vib": 1.60, "freq": 40.0, "mt": -24.5, "mv": 1.62, "md": 0.395},
        {"name": "Hist-W05 Deep Shadow Cooling", "amb": 20.0, "pt": -33.0, "f": 820.0, "vib": 1.90, "freq": 43.0, "mt": -33.2, "mv": 1.92, "md": 0.470},
        {"name": "Hist-W06 Acoustic Excitation Band", "amb": 20.0, "pt": 34.0, "f": 1400.0, "vib": 5.10, "freq": 68.0, "mt": 34.3, "mv": 5.15, "md": 0.340},
        {"name": "Hist-W07 Thruster Firing Vibration", "amb": 21.0, "pt": 38.0, "f": 1650.0, "vib": 6.40, "freq": 74.0, "mt": 38.4, "mv": 6.48, "md": 0.425},
        {"name": "Hist-W08 Harmonic Resonance Shift", "amb": 20.0, "pt": 42.0, "f": 1750.0, "vib": 7.30, "freq": 80.0, "mt": 42.2, "mv": 7.35, "md": 0.495},
        {"name": "Hist-W09 Coupled Warm & Vib Warn", "amb": 20.0, "pt": 69.0, "f": 1450.0, "vib": 5.25, "freq": 64.0, "mt": 69.5, "mv": 5.30, "md": 0.625},
        {"name": "Hist-W10 Elevated Displacement Drift", "amb": 20.0, "pt": 58.0, "f": 1550.0, "vib": 4.75, "freq": 60.0, "mt": 58.2, "mv": 4.80, "md": 0.545},
    ]

    abnormal_specs = [
        {"name": "Hist-A01 Severe Thermal Excursion", "amb": 20.0, "pt": 95.0, "f": 1600.0, "vib": 2.40, "freq": 46.0, "mt": 95.6, "mv": 2.45, "md": 0.675},
        {"name": "Hist-A02 Peak Solar Overheat", "amb": 22.0, "pt": 108.0, "f": 1850.0, "vib": 2.90, "freq": 50.0, "mt": 108.4, "mv": 2.94, "md": 0.810},
        {"name": "Hist-A03 Cryogenic Eclipse Extreme", "amb": 20.0, "pt": -46.0, "f": 1200.0, "vib": 2.20, "freq": 42.0, "mt": -46.5, "mv": 2.25, "md": 0.590},
        {"name": "Hist-A04 Launch Acoustic Peak", "amb": 20.0, "pt": 33.0, "f": 2200.0, "vib": 9.40, "freq": 86.0, "mt": 33.4, "mv": 9.52, "md": 0.620},
        {"name": "Hist-A05 High-G Random Vibration", "amb": 20.0, "pt": 37.0, "f": 2500.0, "vib": 11.20, "freq": 94.0, "mt": 37.2, "mv": 11.35, "md": 0.785},
        {"name": "Hist-A06 Coupled Thermal-Vib Overload", "amb": 20.0, "pt": 94.0, "f": 2350.0, "vib": 9.80, "freq": 90.0, "mt": 94.5, "mv": 9.90, "md": 1.180},
        {"name": "Hist-A07 Stiffness Loss Signature", "amb": 20.0, "pt": 62.0, "f": 2100.0, "vib": 7.90, "freq": 82.0, "mt": 62.4, "mv": 7.95, "md": 1.050},
        {"name": "Hist-A08 Delamination-Like Response", "amb": 21.0, "pt": 88.0, "f": 2600.0, "vib": 10.60, "freq": 98.0, "mt": 88.5, "mv": 10.72, "md": 1.420},
        {"name": "Hist-A09 Sustained Thermo-Vib Fault", "amb": 20.0, "pt": 101.0, "f": 2450.0, "vib": 9.20, "freq": 88.0, "mt": 101.3, "mv": 9.28, "md": 1.290},
        {"name": "Hist-A10 Extreme Combined Excursion", "amb": 20.0, "pt": 114.0, "f": 2800.0, "vib": 12.10, "freq": 104.0, "mt": 114.5, "mv": 12.25, "md": 1.560},
    ]

    demo_specs = [
        {"name": "Normal Reference Demo", "amb": 20.0, "pt": 28.0, "f": 800.0, "vib": 1.10, "freq": 40.0, "mt": 28.2, "mv": 1.12, "md": 0.115, "is_demo": True, "expected_health": "Healthy"},
        {"name": "Thermal Warning Demo", "amb": 20.0, "pt": 78.0, "f": 1100.0, "vib": 2.20, "freq": 48.0, "mt": 78.5, "mv": 2.25, "md": 0.540, "is_demo": True, "expected_health": "Warning"},
        {"name": "Critical Condition Demo", "amb": 20.0, "pt": 102.0, "f": 2400.0, "vib": 10.40, "freq": 92.0, "mt": 102.4, "mv": 10.50, "md": 1.380, "is_demo": True, "expected_health": "Abnormal"},
    ]

    labeled: List[Dict[str, Any]] = []
    for item in normal_specs:
        labeled.append({**item, "is_demo": False, "expected_health": "Healthy"})
    for item in warning_specs:
        labeled.append({**item, "is_demo": False, "expected_health": "Warning"})
    for item in abnormal_specs:
        labeled.append({**item, "is_demo": False, "expected_health": "Abnormal"})
    labeled.extend(demo_specs)
    return labeled


def seed_investigation_history(clean_first: bool = False) -> Dict[str, Any]:
    """
    Idempotently seed 30 historical experiments + 3 demonstration experiments.
    If all 33 named experiments already exist, returns immediately without creating duplicates.
    """
    Base.metadata.create_all(bind=engine)
    ensure_schema_columns()

    specs = _build_seed_specs()
    target_names = [s["name"] for s in specs]

    with SessionLocal() as db:
        get_or_create_thresholds(db)
        if clean_first:
            db.query(AlertRecord).delete()
            db.query(SensorReading).delete()
            db.query(SimulationRun).delete()
            db.query(SavedExperiment).delete()
            db.commit()
            simulation_engine.current_run_id = None
            simulation_engine.tick = 0
            simulation_engine.latest_snapshot = None

        existing_names = {
            row[0]
            for row in db.query(SavedExperiment.name)
            .filter(SavedExperiment.name.in_(target_names))
            .all()
        }

    missing_specs = [s for s in specs if s["name"] not in existing_names]
    if not missing_specs:
        with SessionLocal() as db:
            return {
                "seeded": False,
                "message": "All 33 synthetic historical and demonstration experiments already exist.",
                "saved_experiments": db.query(SavedExperiment).count(),
                "sensor_readings": db.query(SensorReading).count(),
                "alert_records": db.query(AlertRecord).count(),
            }

    base_time = datetime.now(timezone.utc) - timedelta(hours=len(missing_specs) + 1)
    created_hist = 0
    created_demo = 0
    health_counts = {"Healthy": 0, "Warning": 0, "Abnormal": 0}

    for idx, spec in enumerate(missing_specs):
        kind_label = "Demonstration experiment" if spec["is_demo"] else "Historical investigation"
        notes = f"{SEED_TAG} {kind_label} ({spec['expected_health']} band target)."

        snap = simulation_engine.apply_manual_experiment(
            {
                "experiment_name": spec["name"],
                "material_id": "al_6061_t6",
                "ambient_temp_c": spec["amb"],
                "panel_temp_c": spec["pt"],
                "length_mm": 300.0,
                "width_mm": 200.0,
                "face_thickness_mm": 1.0,
                "core_thickness_mm": 13.0,
                "applied_force_n": spec["f"],
                "applied_area_m2": None,
                "vibration_accel_ms2": spec["vib"],
                "vibration_freq_hz": spec["freq"],
                "measurement_override": True,
                "measured_temp_c": spec["mt"],
                "measured_vib_ms2": spec["mv"],
                "measured_disp_mm": spec["md"],
                "run_ml_now": True,
                "notes": notes,
            }
        )

        # Verify actual rule-based monitor output matches expected health tier without forcing it
        actual_health = snap["health_status"]
        if actual_health != spec["expected_health"]:
            raise RuntimeError(
                f"Seed '{spec['name']}' evaluated to {actual_health}, expected {spec['expected_health']}"
            )
        health_counts[actual_health] += 1

        saved = simulation_engine.save_current_experiment(name=spec["name"], notes=notes)

        # Backdate timestamps sequentially so historical trends are strictly chronological
        ts = base_time + timedelta(hours=idx)
        with SessionLocal() as db:
            sr = db.query(SensorReading).order_by(SensorReading.id.desc()).first()
            if sr is not None:
                sr.timestamp = ts
            se = db.query(SavedExperiment).filter(SavedExperiment.id == saved["id"]).first()
            if se is not None:
                se.created_at = ts
            ar = db.query(AlertRecord).order_by(AlertRecord.id.desc()).first()
            if ar is not None and ar.scenario == "manual_experiment" and abs(ar.temperature_c - snap["temperature_c"]) < 0.05:
                ar.timestamp = ts
            db.commit()

        if spec["is_demo"]:
            created_demo += 1
        else:
            created_hist += 1

    with SessionLocal() as db:
        return {
            "seeded": True,
            "created_historical": created_hist,
            "created_demonstration": created_demo,
            "health_distribution": health_counts,
            "saved_experiments": db.query(SavedExperiment).count(),
            "sensor_readings": db.query(SensorReading).count(),
            "alert_records": db.query(AlertRecord).count(),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed ChronoSat synthetic engineering history.")
    parser.add_argument("--clean", action="store_true", help="Clear existing records before seeding.")
    args = parser.parse_args()
    result = seed_investigation_history(clean_first=args.clean)
    print(result)
