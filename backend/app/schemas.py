"""Pydantic schemas for ChronoSat request validation and typed API responses."""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

ScenarioType = Literal["normal", "high_temperature", "high_vibration", "abnormal_damage"]
MaterialId = Literal["al_6061_t6", "al_5052_h32"]


class SimulationScenarioRequest(BaseModel):
    scenario: ScenarioType


class SimulationParamsRequest(BaseModel):
    speed_hz: Optional[float] = Field(default=None, ge=0.2, le=5.0)
    noise_scale: Optional[float] = Field(default=None, ge=0.0, le=3.0)
    applied_force_n: Optional[float] = Field(default=None, ge=10.0, le=50000.0)


class ThresholdUpdateRequest(BaseModel):
    temp_warning_high_c: float = Field(ge=20.0, le=200.0)
    temp_abnormal_high_c: float = Field(ge=30.0, le=250.0)
    temp_warning_low_c: float = Field(ge=-150.0, le=20.0)
    temp_abnormal_low_c: float = Field(ge=-200.0, le=10.0)
    vibration_warning_ms2: float = Field(ge=0.5, le=30.0)
    vibration_abnormal_ms2: float = Field(ge=1.0, le=50.0)
    displacement_warning_mm: float = Field(ge=0.05, le=10.0)
    displacement_abnormal_mm: float = Field(ge=0.1, le=20.0)


class CalculationRequest(BaseModel):
    temperature_c: float = Field(default=65.0, ge=-180.0, le=300.0)
    reference_temp_c: float = Field(default=20.0, ge=-50.0, le=100.0)
    length_mm: float = Field(default=300.0, gt=10.0, le=5000.0)
    width_mm: float = Field(default=200.0, gt=10.0, le=5000.0)
    face_thickness_mm: float = Field(default=1.0, gt=0.1, le=20.0)
    core_thickness_mm: float = Field(default=13.0, gt=1.0, le=100.0)
    applied_force_n: float = Field(default=1200.0, ge=0.0, le=200000.0)
    applied_area_m2: Optional[float] = Field(default=None, gt=1e-7, le=1.0)
    vibration_amplitude_ms2: float = Field(default=2.0, ge=0.0, le=100.0)
    vibration_freq_hz: float = Field(default=42.0, ge=1.0, le=500.0)
    material_id: MaterialId = "al_6061_t6"


class ManualExperimentRequest(BaseModel):
    experiment_name: str = Field(default="Manual Experiment", min_length=1, max_length=120)
    material_id: MaterialId = "al_6061_t6"

    # Operating conditions (engineering model inputs)
    ambient_temp_c: float = Field(default=20.0, ge=-100.0, le=150.0)
    panel_temp_c: float = Field(default=80.0, ge=-150.0, le=300.0)
    length_mm: float = Field(default=300.0, gt=10.0, le=5000.0)
    width_mm: float = Field(default=200.0, gt=10.0, le=5000.0)
    face_thickness_mm: float = Field(default=1.0, gt=0.1, le=20.0)
    core_thickness_mm: float = Field(default=13.0, gt=1.0, le=100.0)
    applied_force_n: float = Field(default=500.0, ge=0.0, le=200000.0)
    applied_area_m2: Optional[float] = Field(default=None, gt=1e-7, le=1.0)
    vibration_accel_ms2: float = Field(default=5.0, ge=0.0, le=100.0)
    vibration_freq_hz: float = Field(default=45.0, ge=1.0, le=500.0)

    # Simulated sensor measurements (monitoring inputs)
    measurement_override: bool = False
    measured_temp_c: Optional[float] = Field(default=None, ge=-150.0, le=300.0)
    measured_vib_ms2: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    measured_disp_mm: Optional[float] = Field(default=None, ge=0.0, le=50.0)

    run_ml_now: bool = True
    notes: Optional[str] = ""


class MeasurementUpdateRequest(BaseModel):
    measured_temp_c: float = Field(ge=-150.0, le=300.0)
    measured_vib_ms2: float = Field(ge=0.0, le=100.0)
    measured_disp_mm: float = Field(ge=0.0, le=50.0)
    run_ml_now: bool = True


class SaveExperimentRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    notes: Optional[str] = ""


class MlAnalyzeRequest(BaseModel):
    temperature_c: Optional[float] = Field(default=None, ge=-150.0, le=300.0)
    vibration_rms_ms2: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    displacement_mm: Optional[float] = Field(default=None, ge=0.0, le=50.0)
    thermal_strain_ue: Optional[float] = None
    nominal_stress_mpa: Optional[float] = None
