"""
ChronoSat Simulation & Experiment Engine.

Supports two strictly separated modes:
  - Mode A (manual_experiment): User-configured operating conditions + optional manual
    sensor measurements, evaluated step-by-step via analytical formulas, rules, and ML.
  - Mode B (scenario_simulation): Reproducible predefined scenarios (normal,
    high_temperature, high_vibration, abnormal_damage) with Step Forward deltas.
"""

import json
import math
from datetime import datetime, timezone
from threading import Lock
from typing import Any, Dict, Optional

import numpy as np
from sqlalchemy.orm import Session

from ..calculations.mechanics import (
    calculate_material_behaviour,
    generate_vibration_waveform,
)
from ..config import DEFAULT_THRESHOLDS, REFERENCE_TEMP_C, VALID_SCENARIOS
from ..database import SessionLocal
from ..models import AlertRecord, SavedExperiment, SensorReading, SimulationRun, ThresholdConfig
from ..monitoring.ml_detector import IsolationForestDetector
from ..monitoring.rules import evaluate_rule_based_health


SCENARIO_DESCRIPTIONS: Dict[str, Dict[str, Any]] = {
    "normal": {
        "name": "Normal Conditions",
        "description": "Mild orbital temperature variation (20–38 °C) with low background structural vibration (~0.8–1.6 m/s²).",
        "starting_conditions": "T_start ≈ 28 °C, Vib ≈ 1.15 m/s², Axial Force = 1200 N, Noise = 1.0×",
        "target_temp_c": "20–38 °C",
        "target_vib_ms2": "0.8–1.6 m/s²",
    },
    "high_temperature": {
        "name": "High Temperature",
        "description": "Simulated solar thermal soak (70–106 °C) driving significant thermal expansion ΔL = α·L·ΔT.",
        "starting_conditions": "T ramps 42 → 105 °C, Vib ≈ 1.35 m/s², Axial Force ramps +35%",
        "target_temp_c": "70–106 °C",
        "target_vib_ms2": "1.1–1.7 m/s²",
    },
    "high_vibration": {
        "name": "High Vibration",
        "description": "Simulated launch/reaction-wheel harmonic excitation (6.0–10.8 m/s² RMS) at nominal temperature.",
        "starting_conditions": "T ≈ 30 °C, Vib ramps 3.0 → 10.8 m/s² at 78 Hz, Axial Force ramps +90%",
        "target_temp_c": "24–36 °C",
        "target_vib_ms2": "6.0–10.8 m/s²",
    },
    "abnormal_damage": {
        "name": "Abnormal / Damage-Like Condition",
        "description": (
            "Coupled anomaly scenario combining elevated thermal load, high vibration, and extra localized "
            "compliance deflection. Visualized as a simulated scenario indicator zone, NOT confirmed physical damage."
        ),
        "starting_conditions": "T ramps 55 → 100 °C, Vib ramps 4.2 → 11.5 m/s² at 96 Hz, extra compliance proxy",
        "target_temp_c": "76–102 °C",
        "target_vib_ms2": "7.2–11.5 m/s²",
    },
}


def get_or_create_thresholds(db: Session) -> Dict[str, float]:
    cfg = db.query(ThresholdConfig).first()
    if cfg is None:
        cfg = ThresholdConfig(**DEFAULT_THRESHOLDS)
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return {
        "temp_warning_high_c": cfg.temp_warning_high_c,
        "temp_abnormal_high_c": cfg.temp_abnormal_high_c,
        "temp_warning_low_c": cfg.temp_warning_low_c,
        "temp_abnormal_low_c": cfg.temp_abnormal_low_c,
        "vibration_warning_ms2": cfg.vibration_warning_ms2,
        "vibration_abnormal_ms2": cfg.vibration_abnormal_ms2,
        "displacement_warning_mm": cfg.displacement_warning_mm,
        "displacement_abnormal_mm": cfg.displacement_abnormal_mm,
    }


class SimulationEngine:
    """Thread-safe ChronoSat state machine supporting Manual Experiment Mode & Scenario Simulation Mode."""

    def __init__(self) -> None:
        self._lock = Lock()
        self.ml_detector = IsolationForestDetector()
        self.running: bool = False
        # Default initial engineering baseline configuration (manual-first)
        self.source_mode: str = "manual_experiment"
        self.scenario: str = "manual_experiment"
        self.experiment_name: str = "Initial Engineering Reference (25 °C, 500 N)"
        self.speed_hz: float = 1.0
        self.noise_scale: float = 1.0
        self.applied_force_n: float = 500.0
        self.tick: int = 0
        self.current_run_id: Optional[int] = None
        self.rng = np.random.default_rng(42)

        self.latest_snapshot: Optional[Dict[str, Any]] = None
        self.latest_calculations: Optional[Dict[str, Any]] = None
        self.latest_ml_result: Optional[Dict[str, Any]] = None
        self.previous_step_values: Optional[Dict[str, float]] = None

        # Preserved Mode A manual configuration (never silently overwritten by scenarios)
        self.manual_config: Dict[str, Any] = {
            "experiment_name": "Initial Engineering Reference (25 °C, 500 N)",
            "material_id": "al_6061_t6",
            "ambient_temp_c": 20.0,
            "panel_temp_c": 25.0,
            "length_mm": 300.0,
            "width_mm": 200.0,
            "face_thickness_mm": 1.0,
            "core_thickness_mm": 13.0,
            "applied_force_n": 500.0,
            "applied_area_m2": None,
            "vibration_accel_ms2": 1.0,
            "vibration_freq_hz": 42.0,
            "measurement_override": False,
            "measured_temp_c": 25.0,
            "measured_vib_ms2": 1.0,
            "measured_disp_mm": 0.08,
            "notes": "Initial engineering baseline state",
        }

    def initialize_from_db(self) -> None:
        """Ensure DB has threshold config and an initial engineering reference state (no auto-simulation)."""
        with SessionLocal() as db:
            get_or_create_thresholds(db)
            latest = db.query(SensorReading).order_by(SensorReading.id.desc()).first()
            if latest is None:
                self.source_mode = "manual_experiment"
                self.scenario = "manual_experiment"
                self.experiment_name = self.manual_config["experiment_name"]
                run = SimulationRun(
                    scenario="manual_experiment",
                    source_mode="manual_experiment",
                    experiment_name=self.experiment_name,
                    status="manual",
                    notes="Initial engineering reference state on startup",
                )
                db.add(run)
                db.commit()
                db.refresh(run)
                self.current_run_id = run.id
                self.tick = 0
                self._execute_manual_unlocked(db, run, run_ml_now=True)
            else:
                self.current_run_id = latest.run_id
                self.scenario = latest.scenario
                self.source_mode = latest.source_mode or "scenario_simulation"
                self.experiment_name = latest.experiment_name or latest.scenario
                self.tick = latest.tick
                self.latest_calculations = calculate_material_behaviour(
                    temperature_c=latest.temperature_c,
                    applied_force_n=self.applied_force_n,
                    vibration_amplitude_ms2=latest.vibration_rms_ms2,
                )
                self.latest_ml_result = self.ml_detector.evaluate(
                    temperature_c=latest.temperature_c,
                    vibration_rms_ms2=latest.vibration_rms_ms2,
                    displacement_mm=latest.displacement_mm,
                    thermal_strain_ue=latest.strain_ue,
                    nominal_stress_mpa=latest.nominal_stress_mpa,
                )
                self.latest_snapshot = self._reading_to_snapshot(latest)

    def _ensure_active_run(self, db: Session, force_new: bool = False) -> SimulationRun:
        if not force_new and self.current_run_id is not None:
            run = db.query(SimulationRun).filter(SimulationRun.id == self.current_run_id).first()
            if run is not None and run.status != "reset" and run.source_mode == self.source_mode:
                return run
        run = SimulationRun(
            scenario=self.scenario,
            source_mode=self.source_mode,
            experiment_name=self.experiment_name,
            status="running" if self.running else "paused",
            notes=f"{self.source_mode}: {self.experiment_name}",
        )
        db.add(run)
        db.commit()
        db.refresh(run)
        self.current_run_id = run.id
        self.tick = 0
        return run

    # ------------------------------------------------------------------
    # MODE A: MANUAL EXPERIMENT MODE
    # ------------------------------------------------------------------
    def apply_manual_experiment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            self.running = False
            self.source_mode = "manual_experiment"
            self.scenario = "manual_experiment"
            self.manual_config.update(params)
            self.experiment_name = params.get("experiment_name") or "Manual Experiment"

            with SessionLocal() as db:
                # Close active scenario run cleanly if switching modes
                if self.current_run_id is not None:
                    prev = db.query(SimulationRun).filter(SimulationRun.id == self.current_run_id).first()
                    if prev is not None and prev.source_mode != "manual_experiment" and prev.total_ticks > 0:
                        prev.status = "completed"
                        prev.ended_at = datetime.now(timezone.utc)
                        db.commit()

                run = self._ensure_active_run(db)
                run.experiment_name = self.experiment_name
                run.status = "manual"

                return self._execute_manual_unlocked(db, run, run_ml_now=bool(params.get("run_ml_now", True)))

    def update_manual_measurements(
        self,
        measured_temp_c: float,
        measured_vib_ms2: float,
        measured_disp_mm: float,
        run_ml_now: bool = True,
    ) -> Dict[str, Any]:
        with self._lock:
            self.running = False
            self.source_mode = "manual_experiment"
            self.scenario = "manual_experiment"
            self.manual_config["measurement_override"] = True
            self.manual_config["measured_temp_c"] = measured_temp_c
            self.manual_config["measured_vib_ms2"] = measured_vib_ms2
            self.manual_config["measured_disp_mm"] = measured_disp_mm
            with SessionLocal() as db:
                run = self._ensure_active_run(db)
                return self._execute_manual_unlocked(db, run, run_ml_now=run_ml_now)

    def _execute_manual_unlocked(
        self,
        db: Session,
        run: SimulationRun,
        run_ml_now: bool = True,
    ) -> Dict[str, Any]:
        cfg = self.manual_config
        self.tick += 1

        waveform = generate_vibration_waveform(
            rms_target_ms2=float(cfg["vibration_accel_ms2"]),
            dominant_freq_hz=float(cfg["vibration_freq_hz"]),
            rng=self.rng,
        )
        calc = calculate_material_behaviour(
            temperature_c=float(cfg["panel_temp_c"]),
            reference_temp_c=float(cfg["ambient_temp_c"]),
            length_mm=float(cfg["length_mm"]),
            width_mm=float(cfg["width_mm"]),
            face_thickness_mm=float(cfg["face_thickness_mm"]),
            core_thickness_mm=float(cfg["core_thickness_mm"]),
            applied_force_n=float(cfg["applied_force_n"]),
            applied_area_m2=cfg.get("applied_area_m2"),
            vibration_amplitude_ms2=float(cfg["vibration_accel_ms2"]),
            vibration_freq_hz=float(cfg["vibration_freq_hz"]),
            material_id=str(cfg["material_id"]),
            waveform_samples=waveform,
        )

        model_vib_rms = calc["formulas"]["vibration_rms"]["output_ms2"]
        model_disp_mm = calc["estimated_displacement_mm"]

        if cfg.get("measurement_override"):
            mon_temp_c = float(cfg["measured_temp_c"])
            mon_vib_ms2 = float(cfg["measured_vib_ms2"])
            mon_disp_mm = float(cfg["measured_disp_mm"])
            measurement_source = "User-Entered Simulated Measurements"
            # Compute effective strain corresponding to the measured temperature so ML
            # evaluates a consistent tuple unless displacement/vibration themselves are anomalous
            from ..config import AL_6061_T6_CTE_PER_C
            cte = float(calc["inputs"].get("alpha_per_c", AL_6061_T6_CTE_PER_C))
            mon_strain_ue = round(cte * (mon_temp_c - float(cfg["ambient_temp_c"])) * 1e6, 3)
        else:
            mon_temp_c = float(cfg["panel_temp_c"])
            mon_vib_ms2 = model_vib_rms
            mon_disp_mm = model_disp_mm
            measurement_source = "Derived from Manual Operating Conditions"
            mon_strain_ue = calc["formulas"]["strain"]["thermal_strain_ue"]

        thermal_exp_mm = calc["formulas"]["thermal_expansion"]["output_mm"]
        strain_ue = mon_strain_ue
        nominal_stress_mpa = calc["formulas"]["stress"]["output_mpa"]

        thresholds = get_or_create_thresholds(db)
        rule_res = evaluate_rule_based_health(
            temperature_c=mon_temp_c,
            vibration_rms_ms2=mon_vib_ms2,
            displacement_mm=mon_disp_mm,
            thresholds=thresholds,
        )

        if run_ml_now:
            ml_res = self.ml_detector.evaluate(
                temperature_c=mon_temp_c,
                vibration_rms_ms2=mon_vib_ms2,
                displacement_mm=mon_disp_mm,
                thermal_strain_ue=strain_ue,
                nominal_stress_mpa=nominal_stress_mpa,
            )
        else:
            ml_res = {
                "is_anomaly": False,
                "label": "Not Run",
                "anomaly_score": 0.0,
                "analyzed_features": [],
                "feature_contributions": [],
                "training_samples": self.ml_detector.training_samples_count,
                "explanation": "ML Isolation Forest was skipped for this step; click 'Run ML Analysis' to evaluate.",
                "disclaimer": "Isolation Forest detects statistical pattern outliers, not confirmed physical damage.",
            }

        reading = SensorReading(
            run_id=run.id,
            tick=self.tick,
            scenario="manual_experiment",
            source_mode="manual_experiment",
            experiment_name=self.experiment_name,
            temperature_c=round(mon_temp_c, 3),
            vibration_rms_ms2=round(mon_vib_ms2, 4),
            displacement_mm=round(mon_disp_mm, 4),
            thermal_expansion_mm=thermal_exp_mm,
            strain_ue=strain_ue,
            nominal_stress_mpa=nominal_stress_mpa,
            health_status=rule_res["health_status"],
            triggered_rules=json.dumps(rule_res["triggered_rules"]),
            ml_is_anomaly=bool(ml_res["is_anomaly"]),
            ml_anomaly_score=float(ml_res["anomaly_score"]),
            ml_explanation=ml_res["explanation"],
        )
        db.add(reading)
        run.total_ticks += 1
        if ml_res["is_anomaly"]:
            run.anomaly_count += 1

        self._record_alert_if_needed(
            db, run, "manual_experiment", rule_res, ml_res,
            mon_temp_c, mon_vib_ms2, mon_disp_mm,
        )

        db.commit()
        db.refresh(reading)

        self.latest_calculations = calc
        self.latest_ml_result = ml_res
        snap = self._reading_to_snapshot(reading)
        snap["measurement_source"] = measurement_source
        snap["manual_config"] = dict(cfg)
        snap["calculations"] = calc
        self.latest_snapshot = snap
        return dict(snap)

    def save_current_experiment(self, name: str, notes: str = "") -> Dict[str, Any]:
        with self._lock:
            snap = self.latest_snapshot
            calc = self.latest_calculations
            if snap is None or calc is None:
                raise ValueError("No experiment or simulation state available to save.")

            cfg = self.manual_config
            with SessionLocal() as db:
                saved = SavedExperiment(
                    name=name,
                    mode=self.source_mode,
                    material_id=str(calc.get("material_id", "al_6061_t6")),
                    ambient_temp_c=float(calc["inputs"]["reference_temp_c"]),
                    panel_temp_c=float(calc["inputs"]["temperature_c"]),
                    delta_t_c=float(calc["inputs"]["delta_t_c"]),
                    length_mm=float(calc["inputs"]["length_mm"]),
                    width_mm=float(calc["inputs"]["width_mm"]),
                    face_thickness_mm=float(calc["inputs"]["face_thickness_mm"]),
                    core_thickness_mm=float(calc["inputs"]["core_thickness_mm"]),
                    applied_force_n=float(calc["inputs"]["applied_force_n"]),
                    applied_area_m2=float(calc["inputs"]["face_cross_section_area_m2"]),
                    vibration_accel_ms2=float(snap["vibration_rms_ms2"]),
                    vibration_freq_hz=float(calc["inputs"].get("vibration_freq_hz", 42.0)),
                    measurement_override=bool(cfg.get("measurement_override", False)) if self.source_mode == "manual_experiment" else False,
                    measured_temp_c=float(snap["temperature_c"]),
                    measured_vib_ms2=float(snap["vibration_rms_ms2"]),
                    measured_disp_mm=float(snap["displacement_mm"]),
                    thermal_expansion_mm=float(snap["thermal_expansion_mm"]),
                    nominal_stress_mpa=float(snap["nominal_stress_mpa"]),
                    strain_ue=float(snap["strain_ue"]),
                    total_mass_kg=float(calc["formulas"]["mass"]["total_sandwich_mass_kg"]),
                    health_status=str(snap["health_status"]),
                    ml_is_anomaly=bool(snap["ml_is_anomaly"]),
                    ml_anomaly_score=float(snap["ml_anomaly_score"]),
                    notes=notes,
                )
                db.add(saved)
                db.commit()
                db.refresh(saved)
                return {
                    "id": saved.id,
                    "name": saved.name,
                    "mode": saved.mode,
                    "created_at": saved.created_at.isoformat(),
                    "health_status": saved.health_status,
                    "ml_is_anomaly": saved.ml_is_anomaly,
                }

    def run_manual_ml_analysis(self, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        with self._lock:
            snap = self.latest_snapshot
            if snap is None:
                raise ValueError("No active reading available.")
            t_c = float(overrides["temperature_c"]) if overrides and overrides.get("temperature_c") is not None else float(snap["temperature_c"])
            v_ms2 = float(overrides["vibration_rms_ms2"]) if overrides and overrides.get("vibration_rms_ms2") is not None else float(snap["vibration_rms_ms2"])
            d_mm = float(overrides["displacement_mm"]) if overrides and overrides.get("displacement_mm") is not None else float(snap["displacement_mm"])
            s_ue = float(overrides["thermal_strain_ue"]) if overrides and overrides.get("thermal_strain_ue") is not None else float(snap["strain_ue"])
            st_mpa = float(overrides["nominal_stress_mpa"]) if overrides and overrides.get("nominal_stress_mpa") is not None else float(snap["nominal_stress_mpa"])

            ml_res = self.ml_detector.evaluate(
                temperature_c=t_c,
                vibration_rms_ms2=v_ms2,
                displacement_mm=d_mm,
                thermal_strain_ue=s_ue,
                nominal_stress_mpa=st_mpa,
            )
            self.latest_ml_result = ml_res
            snap["ml_is_anomaly"] = bool(ml_res["is_anomaly"])
            snap["ml_label"] = ml_res["label"]
            snap["ml_anomaly_score"] = ml_res["anomaly_score"]
            snap["ml_explanation"] = ml_res["explanation"]
            return ml_res

    # ------------------------------------------------------------------
    # MODE B: SCENARIO SIMULATION MODE
    # ------------------------------------------------------------------
    def start(self) -> Dict[str, Any]:
        with self._lock:
            self.source_mode = "scenario_simulation"
            if self.scenario == "manual_experiment":
                self.scenario = "normal"
                self.experiment_name = SCENARIO_DESCRIPTIONS["normal"]["name"]
            self.running = True
            with SessionLocal() as db:
                run = self._ensure_active_run(db)
                run.status = "running"
                db.commit()
                if self.latest_snapshot is None:
                    return self._execute_step_unlocked(db)
                self.latest_snapshot["running"] = True
                return dict(self.latest_snapshot)

    def stop(self) -> Dict[str, Any]:
        with self._lock:
            self.running = False
            with SessionLocal() as db:
                if self.current_run_id is not None:
                    run = db.query(SimulationRun).filter(SimulationRun.id == self.current_run_id).first()
                    if run is not None:
                        run.status = "paused"
                        db.commit()
            if self.latest_snapshot is not None:
                self.latest_snapshot["running"] = False
                return dict(self.latest_snapshot)
            return {"running": False, "scenario": self.scenario}

    def set_scenario(self, scenario: str) -> Dict[str, Any]:
        if scenario not in VALID_SCENARIOS:
            raise ValueError(f"Unsupported scenario: {scenario}")
        with self._lock:
            self.source_mode = "scenario_simulation"
            self.previous_step_values = None
            with SessionLocal() as db:
                if self.current_run_id is not None:
                    prev = db.query(SimulationRun).filter(SimulationRun.id == self.current_run_id).first()
                    if prev is not None and prev.total_ticks > 0:
                        prev.status = "completed"
                        prev.ended_at = datetime.now(timezone.utc)
                        db.commit()
                self.scenario = scenario
                self.experiment_name = SCENARIO_DESCRIPTIONS[scenario]["name"]
                self.tick = 0
                new_run = SimulationRun(
                    scenario=scenario,
                    source_mode="scenario_simulation",
                    experiment_name=self.experiment_name,
                    status="running" if self.running else "paused",
                    notes=SCENARIO_DESCRIPTIONS[scenario]["name"],
                )
                db.add(new_run)
                db.commit()
                db.refresh(new_run)
                self.current_run_id = new_run.id
                return self._execute_step_unlocked(db)

    def update_params(
        self,
        speed_hz: Optional[float] = None,
        noise_scale: Optional[float] = None,
        applied_force_n: Optional[float] = None,
    ) -> Dict[str, Any]:
        with self._lock:
            if speed_hz is not None:
                self.speed_hz = float(speed_hz)
            if noise_scale is not None:
                self.noise_scale = float(noise_scale)
            if applied_force_n is not None:
                self.applied_force_n = float(applied_force_n)
            if self.latest_snapshot is not None:
                self.latest_snapshot["speed_hz"] = self.speed_hz
                self.latest_snapshot["noise_scale"] = self.noise_scale
                self.latest_snapshot["applied_force_n"] = self.applied_force_n
            return {
                "running": self.running,
                "scenario": self.scenario,
                "speed_hz": self.speed_hz,
                "noise_scale": self.noise_scale,
                "applied_force_n": self.applied_force_n,
            }

    def reset(self, clear_history: bool = False) -> Dict[str, Any]:
        with self._lock:
            self.running = False
            self.source_mode = "scenario_simulation"
            self.tick = 0
            self.previous_step_values = None
            self.rng = np.random.default_rng(42)
            with SessionLocal() as db:
                if clear_history:
                    db.query(AlertRecord).delete()
                    db.query(SensorReading).delete()
                    db.query(SimulationRun).delete()
                    db.commit()
                elif self.current_run_id is not None:
                    prev = db.query(SimulationRun).filter(SimulationRun.id == self.current_run_id).first()
                    if prev is not None:
                        prev.status = "reset"
                        prev.ended_at = datetime.now(timezone.utc)
                        db.commit()
                self.scenario = "normal"
                self.experiment_name = SCENARIO_DESCRIPTIONS["normal"]["name"]
                new_run = SimulationRun(
                    scenario="normal",
                    source_mode="scenario_simulation",
                    experiment_name=self.experiment_name,
                    status="paused",
                    notes="Reset to normal scenario baseline",
                )
                db.add(new_run)
                db.commit()
                db.refresh(new_run)
                self.current_run_id = new_run.id
                return self._execute_step_unlocked(db)

    def step(self) -> Dict[str, Any]:
        with self._lock:
            self.source_mode = "scenario_simulation"
            if self.scenario == "manual_experiment":
                self.scenario = "normal"
                self.experiment_name = SCENARIO_DESCRIPTIONS["normal"]["name"]
            with SessionLocal() as db:
                return self._execute_step_unlocked(db)

    def _synthesize_raw_inputs(self) -> Dict[str, float]:
        t = self.tick
        n_scale = self.noise_scale
        ramp = min(1.0, (t + 1) / 6.0)

        if self.scenario == "normal":
            temp = 28.0 + 7.5 * math.sin(t * 0.25) + float(self.rng.normal(0.0, 1.2 * n_scale))
            vib_target = max(0.35, 1.15 + 0.25 * math.cos(t * 0.4) + float(self.rng.normal(0.0, 0.12 * n_scale)))
            extra_compliance_mm = 0.0
            freq_hz = 40.0
            effective_force_n = self.applied_force_n + float(self.rng.normal(0.0, 40.0 * n_scale))
        elif self.scenario == "high_temperature":
            temp = 42.0 + 58.0 * ramp + 4.5 * math.sin(t * 0.3) + float(self.rng.normal(0.0, 1.5 * n_scale))
            vib_target = max(0.5, 1.35 + 0.25 * math.sin(t * 0.45) + float(self.rng.normal(0.0, 0.15 * n_scale)))
            extra_compliance_mm = 0.06 * ramp
            freq_hz = 42.0
            effective_force_n = self.applied_force_n * (1.0 + 0.35 * ramp)
        elif self.scenario == "high_vibration":
            temp = 30.0 + 5.0 * math.sin(t * 0.2) + float(self.rng.normal(0.0, 1.2 * n_scale))
            vib_target = max(1.5, 3.0 + 6.8 * ramp + 1.1 * math.sin(t * 0.7) + float(self.rng.normal(0.0, 0.35 * n_scale)))
            extra_compliance_mm = 0.18 * ramp
            freq_hz = 78.0
            effective_force_n = self.applied_force_n * (1.0 + 0.9 * ramp)
        else:  # abnormal_damage
            temp = 55.0 + 42.0 * ramp + 4.0 * math.sin(t * 0.35) + float(self.rng.normal(0.0, 1.8 * n_scale))
            vib_target = max(2.0, 4.2 + 6.2 * ramp + 1.3 * math.cos(t * 0.6) + float(self.rng.normal(0.0, 0.45 * n_scale)))
            extra_compliance_mm = 0.48 * ramp + abs(float(self.rng.normal(0.0, 0.04 * n_scale)))
            freq_hz = 96.0
            effective_force_n = self.applied_force_n * (1.4 + 0.8 * ramp)

        return {
            "temperature_c": round(temp, 3),
            "vib_target_ms2": round(vib_target, 3),
            "extra_compliance_mm": round(extra_compliance_mm, 5),
            "freq_hz": freq_hz,
            "effective_force_n": max(100.0, round(effective_force_n, 2)),
        }

    def _record_alert_if_needed(
        self,
        db: Session,
        run: SimulationRun,
        scenario_label: str,
        rule_res: Dict[str, Any],
        ml_res: Dict[str, Any],
        temp_c: float,
        vib_ms2: float,
        disp_mm: float,
    ) -> None:
        if rule_res["health_status"] in ("Warning", "Abnormal") or ml_res["is_anomaly"]:
            if rule_res["health_status"] != "Healthy" and ml_res["is_anomaly"]:
                alert_type = "RULE_AND_ML"
            elif ml_res["is_anomaly"]:
                alert_type = "ML_ANOMALY"
            else:
                alert_type = "RULE_THRESHOLD"

            severity = "Abnormal" if (rule_res["health_status"] == "Abnormal" or ml_res["is_anomaly"]) else "Warning"
            reason_parts = []
            if rule_res["triggered_rules"]:
                reason_parts.append("Rules: " + "; ".join(rule_res["triggered_rules"]))
            if ml_res["is_anomaly"]:
                reason_parts.append(f"ML Isolation Forest: {ml_res['explanation']}")

            alert = AlertRecord(
                run_id=run.id,
                alert_type=alert_type,
                severity=severity,
                scenario=scenario_label,
                health_status=rule_res["health_status"],
                temperature_c=round(temp_c, 3),
                vibration_rms_ms2=round(vib_ms2, 4),
                displacement_mm=round(disp_mm, 4),
                trigger_reason=" | ".join(reason_parts),
                ml_anomaly_score=float(ml_res["anomaly_score"]),
            )
            db.add(alert)

    def _execute_step_unlocked(self, db: Session) -> Dict[str, Any]:
        run = self._ensure_active_run(db)
        self.tick += 1
        synth = self._synthesize_raw_inputs()

        waveform = generate_vibration_waveform(
            rms_target_ms2=synth["vib_target_ms2"],
            dominant_freq_hz=synth["freq_hz"],
            rng=self.rng,
        )
        calc = calculate_material_behaviour(
            temperature_c=synth["temperature_c"],
            reference_temp_c=REFERENCE_TEMP_C,
            applied_force_n=synth["effective_force_n"],
            vibration_amplitude_ms2=synth["vib_target_ms2"],
            vibration_freq_hz=synth["freq_hz"],
            material_id="al_6061_t6",
            waveform_samples=waveform,
        )

        vibration_rms = calc["formulas"]["vibration_rms"]["output_ms2"]
        thermal_exp_mm = calc["formulas"]["thermal_expansion"]["output_mm"]
        strain_ue = calc["formulas"]["strain"]["thermal_strain_ue"]
        nominal_stress_mpa = calc["formulas"]["stress"]["output_mpa"]
        displacement_mm = round(calc["estimated_displacement_mm"] + synth["extra_compliance_mm"], 4)

        thresholds = get_or_create_thresholds(db)
        rule_res = evaluate_rule_based_health(
            temperature_c=synth["temperature_c"],
            vibration_rms_ms2=vibration_rms,
            displacement_mm=displacement_mm,
            thresholds=thresholds,
        )
        ml_res = self.ml_detector.evaluate(
            temperature_c=synth["temperature_c"],
            vibration_rms_ms2=vibration_rms,
            displacement_mm=displacement_mm,
            thermal_strain_ue=strain_ue,
            nominal_stress_mpa=nominal_stress_mpa,
        )

        reading = SensorReading(
            run_id=run.id,
            tick=self.tick,
            scenario=self.scenario,
            source_mode="scenario_simulation",
            experiment_name=self.experiment_name,
            temperature_c=synth["temperature_c"],
            vibration_rms_ms2=vibration_rms,
            displacement_mm=displacement_mm,
            thermal_expansion_mm=thermal_exp_mm,
            strain_ue=strain_ue,
            nominal_stress_mpa=nominal_stress_mpa,
            health_status=rule_res["health_status"],
            triggered_rules=json.dumps(rule_res["triggered_rules"]),
            ml_is_anomaly=ml_res["is_anomaly"],
            ml_anomaly_score=ml_res["anomaly_score"],
            ml_explanation=ml_res["explanation"],
        )
        db.add(reading)

        run.total_ticks += 1
        if ml_res["is_anomaly"]:
            run.anomaly_count += 1

        self._record_alert_if_needed(
            db, run, self.scenario, rule_res, ml_res,
            synth["temperature_c"], vibration_rms, displacement_mm,
        )

        db.commit()
        db.refresh(reading)

        deltas = None
        if self.previous_step_values is not None:
            deltas = {
                "delta_temp_c": round(synth["temperature_c"] - self.previous_step_values["temp"], 3),
                "delta_vib_ms2": round(vibration_rms - self.previous_step_values["vib"], 3),
                "delta_disp_mm": round(displacement_mm - self.previous_step_values["disp"], 4),
            }
        self.previous_step_values = {
            "temp": synth["temperature_c"],
            "vib": vibration_rms,
            "disp": displacement_mm,
        }

        self.latest_calculations = calc
        self.latest_ml_result = ml_res
        snap = self._reading_to_snapshot(reading)
        snap["step_deltas"] = deltas
        snap["calculations"] = calc
        self.latest_snapshot = snap
        return dict(snap)

    def _reading_to_snapshot(self, reading: SensorReading) -> Dict[str, Any]:
        abnormal_zone = None
        if reading.scenario == "abnormal_damage":
            abnormal_zone = {
                "x_mm": 45.0,
                "y_mm": 25.0,
                "radius_mm": 38.0,
                "label": "Simulated abnormal-scenario region (visual indicator only — NOT confirmed physical damage)",
            }
        elif reading.scenario == "high_temperature" or (
            reading.source_mode == "manual_experiment" and reading.temperature_c >= 75.0
        ):
            abnormal_zone = {
                "x_mm": 0.0,
                "y_mm": 0.0,
                "radius_mm": 65.0,
                "label": "Elevated thermal condition zone (visual indicator only — NOT FEA thermal contour)",
            }

        return {
            "run_id": reading.run_id,
            "tick": reading.tick,
            "timestamp": reading.timestamp.isoformat(),
            "scenario": reading.scenario,
            "source_mode": reading.source_mode or "scenario_simulation",
            "experiment_name": reading.experiment_name or reading.scenario,
            "running": self.running,
            "speed_hz": self.speed_hz,
            "noise_scale": self.noise_scale,
            "applied_force_n": self.applied_force_n,
            "temperature_c": reading.temperature_c,
            "vibration_rms_ms2": reading.vibration_rms_ms2,
            "displacement_mm": reading.displacement_mm,
            "thermal_expansion_mm": reading.thermal_expansion_mm,
            "strain_ue": reading.strain_ue,
            "nominal_stress_mpa": reading.nominal_stress_mpa,
            "health_status": reading.health_status,
            "triggered_rules": json.loads(reading.triggered_rules or "[]"),
            "ml_is_anomaly": bool(reading.ml_is_anomaly),
            "ml_label": "Anomaly" if reading.ml_is_anomaly else "Normal",
            "ml_anomaly_score": reading.ml_anomaly_score,
            "ml_explanation": reading.ml_explanation,
            "abnormal_zone": abnormal_zone,
            "manual_config": dict(self.manual_config),
            "calculations": self.latest_calculations,
            "disclaimer": (
                "ChronoSat uses simplified 1D engineering models and simulated measurements. "
                "3D deformation is visually exaggerated for clarity and is NOT an FEA result."
            ),
        }


simulation_engine = SimulationEngine()
