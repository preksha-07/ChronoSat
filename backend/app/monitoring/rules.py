"""
Rule-Based Panel Health Monitoring System.

Evaluates incoming simulated telemetry against configurable demonstration thresholds
and classifies panel state into: Healthy, Warning, or Abnormal.
NOTE: Thresholds are demonstration values, NOT certified aerospace safety limits.
"""

from typing import Any, Dict, List


def evaluate_rule_based_health(
    temperature_c: float,
    vibration_rms_ms2: float,
    displacement_mm: float,
    thresholds: Dict[str, float],
) -> Dict[str, Any]:
    triggered_warnings: List[str] = []
    triggered_abnormal: List[str] = []

    # Temperature checks
    if temperature_c >= thresholds["temp_abnormal_high_c"]:
        triggered_abnormal.append(
            f"High temperature {temperature_c:.2f} °C >= abnormal limit {thresholds['temp_abnormal_high_c']:.1f} °C"
        )
    elif temperature_c >= thresholds["temp_warning_high_c"]:
        triggered_warnings.append(
            f"Elevated temperature {temperature_c:.2f} °C >= warning limit {thresholds['temp_warning_high_c']:.1f} °C"
        )

    if temperature_c <= thresholds["temp_abnormal_low_c"]:
        triggered_abnormal.append(
            f"Low temperature {temperature_c:.2f} °C <= abnormal limit {thresholds['temp_abnormal_low_c']:.1f} °C"
        )
    elif temperature_c <= thresholds["temp_warning_low_c"]:
        triggered_warnings.append(
            f"Low temperature {temperature_c:.2f} °C <= warning limit {thresholds['temp_warning_low_c']:.1f} °C"
        )

    # Vibration checks
    if vibration_rms_ms2 >= thresholds["vibration_abnormal_ms2"]:
        triggered_abnormal.append(
            f"Vibration RMS {vibration_rms_ms2:.2f} m/s² >= abnormal limit {thresholds['vibration_abnormal_ms2']:.1f} m/s²"
        )
    elif vibration_rms_ms2 >= thresholds["vibration_warning_ms2"]:
        triggered_warnings.append(
            f"Vibration RMS {vibration_rms_ms2:.2f} m/s² >= warning limit {thresholds['vibration_warning_ms2']:.1f} m/s²"
        )

    # Displacement checks
    if displacement_mm >= thresholds["displacement_abnormal_mm"]:
        triggered_abnormal.append(
            f"Displacement {displacement_mm:.3f} mm >= abnormal limit {thresholds['displacement_abnormal_mm']:.2f} mm"
        )
    elif displacement_mm >= thresholds["displacement_warning_mm"]:
        triggered_warnings.append(
            f"Displacement {displacement_mm:.3f} mm >= warning limit {thresholds['displacement_warning_mm']:.2f} mm"
        )

    if triggered_abnormal:
        status = "Abnormal"
    elif triggered_warnings:
        status = "Warning"
    else:
        status = "Healthy"

    all_triggered = triggered_abnormal + triggered_warnings
    return {
        "health_status": status,
        "triggered_rules": all_triggered,
        "summary": (
            "; ".join(all_triggered)
            if all_triggered
            else "All simulated readings are within nominal demonstration thresholds."
        ),
        "disclaimer": (
            "Rule-based statuses use configurable demonstration thresholds for prototype evaluation, "
            "NOT certified spacecraft qualification or flight safety limits."
        ),
    }
