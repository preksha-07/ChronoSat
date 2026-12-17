"""ChronoSat FastAPI REST API routes for all 9 application modules."""

import json
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..calculations.mechanics import calculate_material_behaviour
from ..config import VALID_SCENARIOS
from ..database import get_db
from ..materials.catalog import (
    GEOMETRY_RATIONALE,
    MATERIALS_CATALOG,
    PROPERTY_EXPLANATIONS,
    SELECTION_RATIONALE,
)
from ..models import AlertRecord, SavedExperiment, SensorReading, SimulationRun, ThresholdConfig
from ..monitoring.rules import evaluate_rule_based_health
from ..schemas import (
    CalculationRequest,
    ManualExperimentRequest,
    MeasurementUpdateRequest,
    MlAnalyzeRequest,
    SaveExperimentRequest,
    SimulationParamsRequest,
    SimulationScenarioRequest,
    ThresholdUpdateRequest,
)
from ..simulation.engine import (
    SCENARIO_DESCRIPTIONS,
    get_or_create_thresholds,
    simulation_engine,
)

router = APIRouter(prefix="/api", tags=["ChronoSat API"])


@router.get("/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "service": "ChronoSat Digital Twin API",
        "ml_model_trained": simulation_engine.ml_detector.is_trained,
    }


@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)) -> Dict[str, Any]:
    snapshot = simulation_engine.latest_snapshot
    if snapshot is None:
        simulation_engine.initialize_from_db()
        snapshot = simulation_engine.latest_snapshot

    total_runs = db.query(SimulationRun).count()
    total_readings = db.query(SensorReading).count()
    total_anomalies = db.query(SensorReading).filter(SensorReading.ml_is_anomaly.is_(True)).count()
    saved_experiments = db.query(SavedExperiment).count()
    recent_alerts = db.query(AlertRecord).order_by(AlertRecord.id.desc()).limit(6).all()

    return {
        "latest": snapshot,
        "summary": {
            "simulation_runs": total_runs,
            "total_readings": total_readings,
            "detected_anomalies": total_anomalies,
            "saved_experiments": saved_experiments,
            "active_scenario": simulation_engine.scenario,
            "source_mode": simulation_engine.source_mode,
            "running": simulation_engine.running,
        },
        "recent_alerts": [
            {
                "id": a.id,
                "run_id": a.run_id,
                "timestamp": a.timestamp.isoformat(),
                "alert_type": a.alert_type,
                "severity": a.severity,
                "scenario": a.scenario,
                "health_status": a.health_status,
                "temperature_c": a.temperature_c,
                "vibration_rms_ms2": a.vibration_rms_ms2,
                "displacement_mm": a.displacement_mm,
                "trigger_reason": a.trigger_reason,
                "ml_anomaly_score": a.ml_anomaly_score,
            }
            for a in recent_alerts
        ],
    }


@router.get("/materials")
def get_materials() -> Dict[str, Any]:
    return {
        "materials": MATERIALS_CATALOG,
        "property_explanations": PROPERTY_EXPLANATIONS,
        "selection_rationale": SELECTION_RATIONALE,
        "geometry_rationale": GEOMETRY_RATIONALE,
    }


@router.post("/calculations/evaluate")
def evaluate_calculations(payload: CalculationRequest) -> Dict[str, Any]:
    return calculate_material_behaviour(
        temperature_c=payload.temperature_c,
        reference_temp_c=payload.reference_temp_c,
        length_mm=payload.length_mm,
        width_mm=payload.width_mm,
        face_thickness_mm=payload.face_thickness_mm,
        core_thickness_mm=payload.core_thickness_mm,
        applied_force_n=payload.applied_force_n,
        applied_area_m2=payload.applied_area_m2,
        vibration_amplitude_ms2=payload.vibration_amplitude_ms2,
        vibration_freq_hz=payload.vibration_freq_hz,
        material_id=payload.material_id,
    )


@router.get("/calculations/scenarios")
def compare_scenario_calculations() -> Dict[str, Any]:
    presets = [
        {"scenario": "normal", "label": "Normal Conditions", "temperature_c": 28.0, "vibration_ms2": 1.15, "force_n": 1200.0},
        {"scenario": "high_temperature", "label": "High Temperature", "temperature_c": 98.0, "vibration_ms2": 1.45, "force_n": 1620.0},
        {"scenario": "high_vibration", "label": "High Vibration", "temperature_c": 31.0, "vibration_ms2": 9.4, "force_n": 2280.0},
        {"scenario": "abnormal_damage", "label": "Abnormal / Damage-Like", "temperature_c": 94.0, "vibration_ms2": 10.1, "force_n": 2640.0},
    ]
    comparisons = []
    for p in presets:
        res = calculate_material_behaviour(
            temperature_c=p["temperature_c"],
            applied_force_n=p["force_n"],
            vibration_amplitude_ms2=p["vibration_ms2"],
        )
        comparisons.append({"scenario": p["scenario"], "label": p["label"], "result": res})
    return {"current_live": simulation_engine.latest_calculations, "scenario_comparisons": comparisons}


# ----------------------------------------------------------------------
# EXPERIMENT WORKBENCH (MODE A: MANUAL EXPERIMENT + SAVED EXPERIMENTS)
# ----------------------------------------------------------------------
@router.post("/experiments/apply")
def apply_manual_experiment(payload: ManualExperimentRequest) -> Dict[str, Any]:
    if payload.measurement_override and (
        payload.measured_temp_c is None
        or payload.measured_vib_ms2 is None
        or payload.measured_disp_mm is None
    ):
        raise HTTPException(
            status_code=400,
            detail="When measurement_override is enabled, measured_temp_c, measured_vib_ms2, and measured_disp_mm are all required.",
        )
    return simulation_engine.apply_manual_experiment(payload.model_dump())


@router.post("/experiments/update-readings")
def update_manual_readings(payload: MeasurementUpdateRequest) -> Dict[str, Any]:
    return simulation_engine.update_manual_measurements(
        measured_temp_c=payload.measured_temp_c,
        measured_vib_ms2=payload.measured_vib_ms2,
        measured_disp_mm=payload.measured_disp_mm,
        run_ml_now=payload.run_ml_now,
    )


@router.post("/experiments/save")
def save_experiment(payload: SaveExperimentRequest) -> Dict[str, Any]:
    try:
        return simulation_engine.save_current_experiment(name=payload.name, notes=payload.notes or "")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/experiments")
def list_saved_experiments(db: Session = Depends(get_db)) -> Dict[str, Any]:
    rows = db.query(SavedExperiment).order_by(SavedExperiment.id.desc()).limit(100).all()
    return {
        "count": len(rows),
        "experiments": [
            {
                "id": e.id,
                "name": e.name,
                "mode": e.mode,
                "created_at": e.created_at.isoformat(),
                "material_id": e.material_id,
                "ambient_temp_c": e.ambient_temp_c,
                "panel_temp_c": e.panel_temp_c,
                "delta_t_c": e.delta_t_c,
                "length_mm": e.length_mm,
                "width_mm": e.width_mm,
                "face_thickness_mm": e.face_thickness_mm,
                "core_thickness_mm": e.core_thickness_mm,
                "applied_force_n": e.applied_force_n,
                "applied_area_m2": e.applied_area_m2,
                "vibration_accel_ms2": e.vibration_accel_ms2,
                "vibration_freq_hz": e.vibration_freq_hz,
                "measurement_override": e.measurement_override,
                "measured_temp_c": e.measured_temp_c,
                "measured_vib_ms2": e.measured_vib_ms2,
                "measured_disp_mm": e.measured_disp_mm,
                "thermal_expansion_mm": e.thermal_expansion_mm,
                "nominal_stress_mpa": e.nominal_stress_mpa,
                "strain_ue": e.strain_ue,
                "total_mass_kg": e.total_mass_kg,
                "health_status": e.health_status,
                "ml_is_anomaly": e.ml_is_anomaly,
                "ml_anomaly_score": e.ml_anomaly_score,
                "notes": e.notes,
            }
            for e in rows
        ],
    }


@router.delete("/experiments/{exp_id}")
def delete_saved_experiment(exp_id: int, db: Session = Depends(get_db)) -> Dict[str, Any]:
    row = db.query(SavedExperiment).filter(SavedExperiment.id == exp_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Saved experiment not found")
    db.delete(row)
    db.commit()
    return {"status": "deleted", "id": exp_id}


# ----------------------------------------------------------------------
# MODE B: SCENARIO SIMULATION CONTROLS
# ----------------------------------------------------------------------
@router.post("/simulation/start")
def start_simulation() -> Dict[str, Any]:
    return simulation_engine.start()


@router.post("/simulation/stop")
def stop_simulation() -> Dict[str, Any]:
    return simulation_engine.stop()


@router.post("/simulation/step")
def step_simulation() -> Dict[str, Any]:
    return simulation_engine.step()


@router.post("/simulation/reset")
def reset_simulation(clear_history: bool = Query(default=False)) -> Dict[str, Any]:
    return simulation_engine.reset(clear_history=clear_history)


@router.post("/simulation/scenario")
def change_scenario(payload: SimulationScenarioRequest) -> Dict[str, Any]:
    if payload.scenario not in VALID_SCENARIOS:
        raise HTTPException(status_code=400, detail="Invalid scenario")
    return simulation_engine.set_scenario(payload.scenario)


@router.post("/simulation/params")
def update_simulation_params(payload: SimulationParamsRequest) -> Dict[str, Any]:
    return simulation_engine.update_params(
        speed_hz=payload.speed_hz,
        noise_scale=payload.noise_scale,
        applied_force_n=payload.applied_force_n,
    )


@router.get("/simulation/scenarios")
def list_scenarios() -> Dict[str, Any]:
    return {
        "current": simulation_engine.scenario,
        "source_mode": simulation_engine.source_mode,
        "running": simulation_engine.running,
        "speed_hz": simulation_engine.speed_hz,
        "noise_scale": simulation_engine.noise_scale,
        "applied_force_n": simulation_engine.applied_force_n,
        "manual_config": simulation_engine.manual_config,
        "scenarios": SCENARIO_DESCRIPTIONS,
    }


@router.get("/sensor/readings")
def get_sensor_readings(
    limit: int = Query(default=50, ge=1, le=500),
    run_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    q = db.query(SensorReading)
    if run_id is not None:
        q = q.filter(SensorReading.run_id == run_id)
    rows = q.order_by(SensorReading.id.desc()).limit(limit).all()
    rows = list(reversed(rows))
    return {
        "latest": simulation_engine.latest_snapshot,
        "count": len(rows),
        "readings": [
            {
                "id": r.id,
                "run_id": r.run_id,
                "tick": r.tick,
                "timestamp": r.timestamp.isoformat(),
                "scenario": r.scenario,
                "source_mode": r.source_mode or "scenario_simulation",
                "experiment_name": r.experiment_name or r.scenario,
                "temperature_c": r.temperature_c,
                "vibration_rms_ms2": r.vibration_rms_ms2,
                "displacement_mm": r.displacement_mm,
                "thermal_expansion_mm": r.thermal_expansion_mm,
                "strain_ue": r.strain_ue,
                "nominal_stress_mpa": r.nominal_stress_mpa,
                "health_status": r.health_status,
                "triggered_rules": json.loads(r.triggered_rules or "[]"),
                "ml_is_anomaly": bool(r.ml_is_anomaly),
                "ml_anomaly_score": r.ml_anomaly_score,
            }
            for r in rows
        ],
    }


@router.get("/monitoring/status")
def get_monitoring_status(db: Session = Depends(get_db)) -> Dict[str, Any]:
    thresholds = get_or_create_thresholds(db)
    snap = simulation_engine.latest_snapshot
    if snap is None:
        simulation_engine.initialize_from_db()
        snap = simulation_engine.latest_snapshot

    rule_eval = evaluate_rule_based_health(
        temperature_c=snap["temperature_c"],
        vibration_rms_ms2=snap["vibration_rms_ms2"],
        displacement_mm=snap["displacement_mm"],
        thresholds=thresholds,
    )
    return {
        "latest": snap,
        "rule_based": rule_eval,
        "thresholds": thresholds,
    }


@router.put("/monitoring/thresholds")
def update_thresholds(payload: ThresholdUpdateRequest, db: Session = Depends(get_db)) -> Dict[str, Any]:
    if payload.temp_abnormal_high_c <= payload.temp_warning_high_c:
        raise HTTPException(status_code=400, detail="Abnormal high temperature must exceed warning high temperature.")
    if payload.temp_abnormal_low_c >= payload.temp_warning_low_c:
        raise HTTPException(status_code=400, detail="Abnormal low temperature must be below warning low temperature.")
    if payload.vibration_abnormal_ms2 <= payload.vibration_warning_ms2:
        raise HTTPException(status_code=400, detail="Abnormal vibration must exceed warning vibration.")
    if payload.displacement_abnormal_mm <= payload.displacement_warning_mm:
        raise HTTPException(status_code=400, detail="Abnormal displacement must exceed warning displacement.")

    cfg = db.query(ThresholdConfig).first()
    if cfg is None:
        cfg = ThresholdConfig(**payload.model_dump())
        db.add(cfg)
    else:
        for k, v in payload.model_dump().items():
            setattr(cfg, k, v)
    db.commit()
    db.refresh(cfg)
    return {"status": "updated", "thresholds": payload.model_dump()}


@router.get("/ml/anomaly")
def get_ml_anomaly() -> Dict[str, Any]:
    snap = simulation_engine.latest_snapshot
    if snap is None:
        simulation_engine.initialize_from_db()
        snap = simulation_engine.latest_snapshot

    ml_detail = simulation_engine.ml_detector.evaluate(
        temperature_c=snap["temperature_c"],
        vibration_rms_ms2=snap["vibration_rms_ms2"],
        displacement_mm=snap["displacement_mm"],
        thermal_strain_ue=snap["strain_ue"],
        nominal_stress_mpa=snap["nominal_stress_mpa"],
    )
    return {
        "model": "Scikit-learn IsolationForest (StandardScaler Pipeline)",
        "latest_reading": {
            "tick": snap["tick"],
            "scenario": snap["scenario"],
            "source_mode": snap.get("source_mode", "scenario_simulation"),
            "experiment_name": snap.get("experiment_name", snap["scenario"]),
            "temperature_c": snap["temperature_c"],
            "vibration_rms_ms2": snap["vibration_rms_ms2"],
            "displacement_mm": snap["displacement_mm"],
            "strain_ue": snap["strain_ue"],
            "nominal_stress_mpa": snap["nominal_stress_mpa"],
        },
        "result": ml_detail,
    }


@router.post("/ml/analyze")
def analyze_ml_manual(payload: Optional[MlAnalyzeRequest] = None) -> Dict[str, Any]:
    overrides = payload.model_dump() if payload is not None else None
    try:
        result = simulation_engine.run_manual_ml_analysis(overrides)
        return {"status": "analyzed", "result": result, "latest": simulation_engine.latest_snapshot}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/analytics/history")
def get_analytics_history(
    limit: int = Query(default=200, ge=10, le=1000),
    scenario: Optional[str] = Query(default=None),
    source_mode: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    q = db.query(SensorReading)
    if scenario and (scenario in VALID_SCENARIOS or scenario == "manual_experiment"):
        q = q.filter(SensorReading.scenario == scenario)
    if source_mode in ("manual_experiment", "scenario_simulation"):
        q = q.filter(SensorReading.source_mode == source_mode)
    rows = q.order_by(SensorReading.id.desc()).limit(limit).all()
    rows = list(reversed(rows))

    records = [
        {
            "id": r.id,
            "run_id": r.run_id,
            "tick": r.tick,
            "timestamp": r.timestamp.isoformat(),
            "scenario": r.scenario,
            "source_mode": r.source_mode or "scenario_simulation",
            "experiment_name": r.experiment_name or r.scenario,
            "temperature_c": r.temperature_c,
            "vibration_rms_ms2": r.vibration_rms_ms2,
            "displacement_mm": r.displacement_mm,
            "thermal_expansion_mm": r.thermal_expansion_mm,
            "strain_ue": r.strain_ue,
            "nominal_stress_mpa": r.nominal_stress_mpa,
            "health_status": r.health_status,
            "ml_is_anomaly": bool(r.ml_is_anomaly),
            "ml_anomaly_score": r.ml_anomaly_score,
        }
        for r in rows
    ]

    scenario_summary: List[Dict[str, Any]] = []
    if records:
        df = pd.DataFrame(records)
        grouped = df.groupby(["scenario", "source_mode"], as_index=False).agg(
            readings=("id", "count"),
            avg_temp_c=("temperature_c", "mean"),
            max_temp_c=("temperature_c", "max"),
            avg_vib_ms2=("vibration_rms_ms2", "mean"),
            max_vib_ms2=("vibration_rms_ms2", "max"),
            avg_disp_mm=("displacement_mm", "mean"),
            max_disp_mm=("displacement_mm", "max"),
            anomalies=("ml_is_anomaly", "sum"),
        )
        for _, row in grouped.iterrows():
            scenario_summary.append(
                {
                    "scenario": str(row["scenario"]),
                    "source_mode": str(row["source_mode"]),
                    "readings": int(row["readings"]),
                    "avg_temp_c": round(float(row["avg_temp_c"]), 2),
                    "max_temp_c": round(float(row["max_temp_c"]), 2),
                    "avg_vib_ms2": round(float(row["avg_vib_ms2"]), 2),
                    "max_vib_ms2": round(float(row["max_vib_ms2"]), 2),
                    "avg_disp_mm": round(float(row["avg_disp_mm"]), 4),
                    "max_disp_mm": round(float(row["max_disp_mm"]), 4),
                    "anomalies": int(row["anomalies"]),
                }
            )

    saved = db.query(SavedExperiment).order_by(SavedExperiment.id.desc()).limit(50).all()
    saved_list = [
        {
            "id": e.id,
            "name": e.name,
            "mode": e.mode,
            "material_id": e.material_id,
            "panel_temp_c": e.panel_temp_c,
            "applied_force_n": e.applied_force_n,
            "measured_temp_c": e.measured_temp_c,
            "measured_vib_ms2": e.measured_vib_ms2,
            "measured_disp_mm": e.measured_disp_mm,
            "thermal_expansion_mm": e.thermal_expansion_mm,
            "nominal_stress_mpa": e.nominal_stress_mpa,
            "total_mass_kg": e.total_mass_kg,
            "health_status": e.health_status,
            "ml_is_anomaly": e.ml_is_anomaly,
            "ml_anomaly_score": e.ml_anomaly_score,
            "created_at": e.created_at.isoformat(),
        }
        for e in saved
    ]

    return {
        "count": len(records),
        "history": records,
        "scenario_summary": scenario_summary,
        "saved_experiments": saved_list,
    }


@router.get("/alerts")
def get_alerts(
    limit: int = Query(default=100, ge=1, le=500),
    severity: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    q = db.query(AlertRecord)
    if severity in ("Warning", "Abnormal"):
        q = q.filter(AlertRecord.severity == severity)
    rows = q.order_by(AlertRecord.id.desc()).limit(limit).all()
    return {
        "count": len(rows),
        "alerts": [
            {
                "id": a.id,
                "run_id": a.run_id,
                "timestamp": a.timestamp.isoformat(),
                "alert_type": a.alert_type,
                "severity": a.severity,
                "scenario": a.scenario,
                "health_status": a.health_status,
                "temperature_c": a.temperature_c,
                "vibration_rms_ms2": a.vibration_rms_ms2,
                "displacement_mm": a.displacement_mm,
                "trigger_reason": a.trigger_reason,
                "ml_anomaly_score": a.ml_anomaly_score,
            }
            for a in rows
        ],
    }


@router.get("/simulations")
def get_simulations(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    runs = db.query(SimulationRun).order_by(SimulationRun.id.desc()).limit(limit).all()
    return {
        "count": len(runs),
        "simulations": [
            {
                "id": r.id,
                "scenario": r.scenario,
                "source_mode": r.source_mode or "scenario_simulation",
                "experiment_name": r.experiment_name or r.scenario,
                "status": r.status,
                "started_at": r.started_at.isoformat() if r.started_at else None,
                "ended_at": r.ended_at.isoformat() if r.ended_at else None,
                "total_ticks": r.total_ticks,
                "anomaly_count": r.anomaly_count,
                "notes": r.notes,
            }
            for r in runs
        ],
    }
