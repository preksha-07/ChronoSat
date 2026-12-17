"""
Scikit-learn Isolation Forest Anomaly Detection Module.

Trained strictly on simulated normal operating readings (multi-feature telemetry).
Detects unusual multi-sensor patterns without claiming confirmed physical damage
or probability of structural failure.
"""

from typing import Any, Dict, List
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ..config import AL_6061_T6_CTE_PER_C, PANEL_LENGTH_MM, REFERENCE_TEMP_C


FEATURE_NAMES = [
    "temperature_c",
    "vibration_rms_ms2",
    "displacement_mm",
    "thermal_strain_ue",
    "nominal_stress_mpa",
]


class IsolationForestDetector:
    """Wrapper around a standardized Scikit-learn Isolation Forest pipeline."""

    def __init__(self, contamination: float = 0.02, random_state: int = 42) -> None:
        self.contamination = contamination
        self.random_state = random_state
        self.pipeline = Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "isolation_forest",
                    IsolationForest(
                        n_estimators=150,
                        contamination=self.contamination,
                        random_state=self.random_state,
                    ),
                ),
            ]
        )
        self.feature_means: np.ndarray | None = None
        self.feature_stds: np.ndarray | None = None
        self.training_samples_count: int = 0
        self.is_trained: bool = False
        self.train_on_normal_baseline()

    def _generate_normal_training_data(self, n_samples: int = 600) -> np.ndarray:
        rng = np.random.default_rng(self.random_state)
        phase = np.linspace(0.0, 12.0 * np.pi, n_samples)

        # Normal orbital operating band: mild thermal cycle + nominal background vibration
        temps = 28.0 + 9.0 * np.sin(phase) + rng.normal(0.0, 1.8, size=n_samples)
        vibs = np.clip(1.15 + 0.28 * np.cos(1.7 * phase) + rng.normal(0.0, 0.16, size=n_samples), 0.35, 2.4)

        delta_t = temps - REFERENCE_TEMP_C
        thermal_exp_mm = np.abs(AL_6061_T6_CTE_PER_C * PANEL_LENGTH_MM * delta_t)
        disps = np.clip(
            thermal_exp_mm + 0.045 * vibs + rng.normal(0.0, 0.012, size=n_samples),
            0.02,
            0.30,
        )
        thermal_strain_ue = AL_6061_T6_CTE_PER_C * delta_t * 1e6
        # Nominal axial preload around 1200 N +/- 120 N over 4e-4 m^2 -> ~3.0 MPa
        stresses = 3.0 + rng.normal(0.0, 0.25, size=n_samples)

        return np.column_stack([temps, vibs, disps, thermal_strain_ue, stresses])

    def train_on_normal_baseline(self, n_samples: int = 600) -> None:
        X_train = self._generate_normal_training_data(n_samples=n_samples)
        self.pipeline.fit(X_train)
        scaler: StandardScaler = self.pipeline.named_steps["scaler"]
        self.feature_means = scaler.mean_.copy()
        self.feature_stds = np.where(scaler.scale_ > 1e-9, scaler.scale_, 1.0)
        self.training_samples_count = int(X_train.shape[0])
        self.is_trained = True

    def evaluate(
        self,
        temperature_c: float,
        vibration_rms_ms2: float,
        displacement_mm: float,
        thermal_strain_ue: float,
        nominal_stress_mpa: float,
    ) -> Dict[str, Any]:
        if not self.is_trained or self.feature_means is None or self.feature_stds is None:
            self.train_on_normal_baseline()

        vec = np.array(
            [[temperature_c, vibration_rms_ms2, displacement_mm, thermal_strain_ue, nominal_stress_mpa]],
            dtype=np.float64,
        )
        pred = int(self.pipeline.predict(vec)[0])  # +1 normal, -1 anomaly
        score = float(self.pipeline.decision_function(vec)[0])  # higher = more normal, <0 = anomaly
        is_anomaly = pred == -1

        z_scores = (vec[0] - self.feature_means) / self.feature_stds
        feature_contributions: List[Dict[str, Any]] = []
        for idx, fname in enumerate(FEATURE_NAMES):
            feature_contributions.append(
                {
                    "feature": fname,
                    "value": round(float(vec[0][idx]), 4),
                    "baseline_mean": round(float(self.feature_means[idx]), 4),
                    "z_score": round(float(z_scores[idx]), 2),
                }
            )

        sorted_drivers = sorted(feature_contributions, key=lambda d: abs(d["z_score"]), reverse=True)
        top_drivers = [f"{d['feature']} (z={d['z_score']:+.1f}σ)" for d in sorted_drivers[:2]]

        if is_anomaly:
            explanation = (
                "Unusual multi-sensor pattern detected relative to simulated normal baseline. "
                f"Primary deviating features: {', '.join(top_drivers)}."
            )
        else:
            explanation = (
                "Multi-sensor telemetry matches the simulated normal operating distribution "
                f"(Isolation Forest score {score:+.3f})."
            )

        return {
            "is_anomaly": is_anomaly,
            "label": "Anomaly" if is_anomaly else "Normal",
            "anomaly_score": round(score, 5),
            "analyzed_features": FEATURE_NAMES,
            "feature_contributions": feature_contributions,
            "training_samples": self.training_samples_count,
            "explanation": explanation,
            "disclaimer": (
                "Isolation Forest detects statistically unusual multi-sensor patterns relative to simulated "
                "normal data. An anomaly is NOT a confirmed physical crack, delamination, or failure diagnosis."
            ),
        }
