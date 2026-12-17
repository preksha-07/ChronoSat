"""Unit tests for rule-based health monitoring and Scikit-learn Isolation Forest."""

from app.config import DEFAULT_THRESHOLDS
from app.monitoring.ml_detector import IsolationForestDetector
from app.monitoring.rules import evaluate_rule_based_health


def test_rule_based_states():
    healthy = evaluate_rule_based_health(28.0, 1.2, 0.12, DEFAULT_THRESHOLDS)
    assert healthy["health_status"] == "Healthy"
    assert healthy["triggered_rules"] == []

    warning = evaluate_rule_based_health(70.0, 1.5, 0.40, DEFAULT_THRESHOLDS)
    assert warning["health_status"] == "Warning"
    assert len(warning["triggered_rules"]) == 1

    abnormal = evaluate_rule_based_health(96.0, 9.5, 1.10, DEFAULT_THRESHOLDS)
    assert abnormal["health_status"] == "Abnormal"
    assert len(abnormal["triggered_rules"]) == 3


def test_isolation_forest_normal_vs_anomaly():
    detector = IsolationForestDetector()
    assert detector.is_trained
    assert detector.training_samples_count == 600

    normal_res = detector.evaluate(
        temperature_c=29.0,
        vibration_rms_ms2=1.15,
        displacement_mm=0.11,
        thermal_strain_ue=212.4,
        nominal_stress_mpa=3.0,
    )
    assert normal_res["is_anomaly"] is False
    assert normal_res["label"] == "Normal"

    anomaly_res = detector.evaluate(
        temperature_c=95.0,
        vibration_rms_ms2=10.2,
        displacement_mm=1.18,
        thermal_strain_ue=1770.0,
        nominal_stress_mpa=6.5,
    )
    assert anomaly_res["is_anomaly"] is True
    assert anomaly_res["label"] == "Anomaly"
    assert len(anomaly_res["feature_contributions"]) == 5
