"""Integration tests for ChronoSat FastAPI endpoints, Manual Experiment Mode, Scenario Mode, DB persistence, and ML."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.simulation.engine import simulation_engine


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        simulation_engine.reset(clear_history=True)
        yield c


def test_health_and_materials(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert "ChronoSat" in r.json()["service"]
    assert r.json()["ml_model_trained"] is True

    m = client.get("/api/materials")
    assert m.status_code == 200
    body = m.json()
    names = [item["name"] for item in body["materials"]]
    assert "Aluminium 6061-T6" in names
    assert "Aluminium 5052-H32" in names
    assert "geometry_rationale" in body
    # Verify all 12 material attributes exist
    for mat in body["materials"]:
        assert "used_in" in mat
        assert "advantages" in mat and len(mat["advantages"]) >= 2
        assert "limitations" in mat and len(mat["limitations"]) >= 2
        assert "selection_decision" in mat


def test_manual_experiment_mode_and_save(client):
    # Illustrative example: 80 C, 500 N, 5 m/s^2
    res = client.post(
        "/api/experiments/apply",
        json={
            "experiment_name": "Demo 80C 500N 5ms2",
            "material_id": "al_6061_t6",
            "ambient_temp_c": 20.0,
            "panel_temp_c": 80.0,
            "length_mm": 300.0,
            "width_mm": 200.0,
            "face_thickness_mm": 1.0,
            "core_thickness_mm": 13.0,
            "applied_force_n": 500.0,
            "vibration_accel_ms2": 5.0,
            "vibration_freq_hz": 45.0,
            "measurement_override": False,
            "run_ml_now": True,
        },
    )
    assert res.status_code == 200
    snap = res.json()
    assert snap["source_mode"] == "manual_experiment"
    assert snap["experiment_name"] == "Demo 80C 500N 5ms2"
    # ΔL = 23.6e-6 * 300 * 60 = 0.4248 mm
    assert abs(snap["thermal_expansion_mm"] - 0.4248) < 1e-3
    # Stress = 500 / 4e-4 = 1.25 MPa
    assert abs(snap["nominal_stress_mpa"] - 1.25) < 1e-3
    assert snap["health_status"] == "Warning"
    assert snap["ml_is_anomaly"] is True

    # Manual measurement override check:
    # 1) Injecting an abnormal displacement (0.95 mm) at low temp (28 C) -> Abnormal + Anomaly
    upd_anom = client.post(
        "/api/experiments/update-readings",
        json={
            "measured_temp_c": 28.0,
            "measured_vib_ms2": 1.1,
            "measured_disp_mm": 0.95,
            "run_ml_now": True,
        },
    )
    assert upd_anom.status_code == 200
    assert upd_anom.json()["health_status"] == "Abnormal"
    assert upd_anom.json()["ml_is_anomaly"] is True

    # 2) Full nominal operating conditions (28 C, 1200 N, 1.1 m/s^2) -> Healthy AND Normal
    nom = client.post(
        "/api/experiments/apply",
        json={
            "experiment_name": "Nominal Baseline Trial",
            "panel_temp_c": 28.0,
            "applied_force_n": 1200.0,
            "vibration_accel_ms2": 1.1,
            "measurement_override": False,
            "run_ml_now": True,
        },
    )
    assert nom.status_code == 200
    assert nom.json()["health_status"] == "Healthy"
    assert nom.json()["ml_is_anomaly"] is False

    # 3) Overriding readings back to nominal (28 C, 1.1, 0.12) under nominal force -> Healthy AND Normal
    upd_norm = client.post(
        "/api/experiments/update-readings",
        json={
            "measured_temp_c": 28.0,
            "measured_vib_ms2": 1.1,
            "measured_disp_mm": 0.12,
            "run_ml_now": True,
        },
    )
    assert upd_norm.status_code == 200
    assert upd_norm.json()["health_status"] == "Healthy"
    assert upd_norm.json()["ml_is_anomaly"] is False

    # Re-apply 80C experiment & save it
    client.post(
        "/api/experiments/apply",
        json={
            "experiment_name": "Saved 80C Trial",
            "panel_temp_c": 80.0,
            "applied_force_n": 500.0,
            "vibration_accel_ms2": 5.0,
        },
    )
    saved = client.post("/api/experiments/save", json={"name": "Saved 80C Trial", "notes": "Audit test"})
    assert saved.status_code == 200
    exp_id = saved.json()["id"]

    listed = client.get("/api/experiments").json()
    assert any(e["id"] == exp_id for e in listed["experiments"])

    # Manual ML endpoint
    ml_manual = client.post("/api/ml/analyze").json()
    assert ml_manual["status"] == "analyzed"
    assert ml_manual["result"]["label"] in ("Normal", "Anomaly")


def test_manual_validation_errors(client):
    # Override without measurement values -> 400
    bad = client.post(
        "/api/experiments/apply",
        json={"measurement_override": True, "panel_temp_c": 50.0},
    )
    assert bad.status_code == 400


def test_all_four_scenarios_and_step_deltas(client):
    for scenario in ("normal", "high_temperature", "high_vibration", "abnormal_damage"):
        res = client.post("/api/simulation/scenario", json={"scenario": scenario})
        assert res.status_code == 200
        last = None
        for _ in range(7):
            step_r = client.post("/api/simulation/step")
            assert step_r.status_code == 200
            last = step_r.json()

        assert last["scenario"] == scenario
        assert last["source_mode"] == "scenario_simulation"
        assert last["step_deltas"] is not None

        dash = client.get("/api/dashboard").json()
        assert dash["latest"]["tick"] == last["tick"]
        assert dash["latest"]["temperature_c"] == last["temperature_c"]

        if scenario == "normal":
            assert last["health_status"] == "Healthy"
            assert last["ml_is_anomaly"] is False
        elif scenario == "high_temperature":
            assert last["temperature_c"] > 80.0
            assert last["health_status"] in ("Warning", "Abnormal")
        elif scenario == "high_vibration":
            assert last["vibration_rms_ms2"] > 7.5
            assert last["health_status"] in ("Warning", "Abnormal")
        elif scenario == "abnormal_damage":
            assert last["health_status"] == "Abnormal"
            assert last["ml_is_anomaly"] is True
            assert last["abnormal_zone"] is not None


def test_alerts_history_and_analytics(client):
    alerts = client.get("/api/alerts").json()
    assert alerts["count"] > 0

    sims = client.get("/api/simulations").json()
    assert sims["count"] >= 4

    analytics = client.get("/api/analytics/history").json()
    assert analytics["count"] >= 28
    assert len(analytics["scenario_summary"]) >= 4
    assert len(analytics["saved_experiments"]) >= 1

    bad = client.put(
        "/api/monitoring/thresholds",
        json={
            "temp_warning_high_c": 95.0,
            "temp_abnormal_high_c": 80.0,
            "temp_warning_low_c": -20.0,
            "temp_abnormal_low_c": -40.0,
            "vibration_warning_ms2": 4.5,
            "vibration_abnormal_ms2": 8.5,
            "displacement_warning_mm": 0.45,
            "displacement_abnormal_mm": 0.85,
        },
    )
    assert bad.status_code == 400


def test_start_stop_reset(client):
    assert client.post("/api/simulation/start").json()["running"] is True
    assert client.post("/api/simulation/stop").json()["running"] is False
    reset_res = client.post("/api/simulation/reset").json()
    assert reset_res["running"] is False
    assert reset_res["scenario"] == "normal"
    assert reset_res["tick"] == 1
