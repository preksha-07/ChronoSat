"""SQLAlchemy ORM models for simulation runs, sensor readings, alerts, thresholds, and saved experiments."""

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id = Column(Integer, primary_key=True, index=True)
    scenario = Column(String(50), nullable=False, default="normal")
    source_mode = Column(String(30), nullable=False, default="scenario_simulation")
    experiment_name = Column(String(120), nullable=True)
    status = Column(String(20), nullable=False, default="running")
    started_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    total_ticks = Column(Integer, default=0, nullable=False)
    anomaly_count = Column(Integer, default=0, nullable=False)
    notes = Column(Text, nullable=True)

    readings = relationship("SensorReading", back_populates="run", cascade="all, delete-orphan")
    alerts = relationship("AlertRecord", back_populates="run", cascade="all, delete-orphan")


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("simulation_runs.id"), nullable=False, index=True)
    tick = Column(Integer, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)
    scenario = Column(String(50), nullable=False)
    source_mode = Column(String(30), nullable=False, default="scenario_simulation")
    experiment_name = Column(String(120), nullable=True)

    # Sensor / measurement values supplied to monitoring
    temperature_c = Column(Float, nullable=False)
    vibration_rms_ms2 = Column(Float, nullable=False)
    displacement_mm = Column(Float, nullable=False)

    # Material behaviour derived outputs
    thermal_expansion_mm = Column(Float, nullable=False)
    strain_ue = Column(Float, nullable=False)
    nominal_stress_mpa = Column(Float, nullable=False)

    # Rule-based monitoring output
    health_status = Column(String(20), nullable=False)
    triggered_rules = Column(Text, nullable=False, default="[]")

    # Isolation Forest ML output
    ml_is_anomaly = Column(Boolean, nullable=False, default=False)
    ml_anomaly_score = Column(Float, nullable=False, default=0.0)
    ml_explanation = Column(Text, nullable=False, default="")

    run = relationship("SimulationRun", back_populates="readings")


class AlertRecord(Base):
    __tablename__ = "alert_records"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("simulation_runs.id"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)
    alert_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    scenario = Column(String(50), nullable=False)
    health_status = Column(String(20), nullable=False)
    temperature_c = Column(Float, nullable=False)
    vibration_rms_ms2 = Column(Float, nullable=False)
    displacement_mm = Column(Float, nullable=False)
    trigger_reason = Column(Text, nullable=False)
    ml_anomaly_score = Column(Float, nullable=True)

    run = relationship("SimulationRun", back_populates="alerts")


class ThresholdConfig(Base):
    __tablename__ = "threshold_configs"

    id = Column(Integer, primary_key=True, index=True)
    temp_warning_high_c = Column(Float, nullable=False)
    temp_abnormal_high_c = Column(Float, nullable=False)
    temp_warning_low_c = Column(Float, nullable=False)
    temp_abnormal_low_c = Column(Float, nullable=False)
    vibration_warning_ms2 = Column(Float, nullable=False)
    vibration_abnormal_ms2 = Column(Float, nullable=False)
    displacement_warning_mm = Column(Float, nullable=False)
    displacement_abnormal_mm = Column(Float, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class SavedExperiment(Base):
    __tablename__ = "saved_experiments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    mode = Column(String(30), nullable=False, default="manual_experiment")
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    material_id = Column(String(40), nullable=False, default="al_6061_t6")

    # Operating conditions
    ambient_temp_c = Column(Float, nullable=False)
    panel_temp_c = Column(Float, nullable=False)
    delta_t_c = Column(Float, nullable=False)
    length_mm = Column(Float, nullable=False)
    width_mm = Column(Float, nullable=False)
    face_thickness_mm = Column(Float, nullable=False)
    core_thickness_mm = Column(Float, nullable=False)
    applied_force_n = Column(Float, nullable=False)
    applied_area_m2 = Column(Float, nullable=False)
    vibration_accel_ms2 = Column(Float, nullable=False)
    vibration_freq_hz = Column(Float, nullable=False)

    # Monitoring measurements
    measurement_override = Column(Boolean, nullable=False, default=False)
    measured_temp_c = Column(Float, nullable=False)
    measured_vib_ms2 = Column(Float, nullable=False)
    measured_disp_mm = Column(Float, nullable=False)

    # Calculated & monitoring outputs
    thermal_expansion_mm = Column(Float, nullable=False)
    nominal_stress_mpa = Column(Float, nullable=False)
    strain_ue = Column(Float, nullable=False)
    total_mass_kg = Column(Float, nullable=False)
    health_status = Column(String(20), nullable=False)
    ml_is_anomaly = Column(Boolean, nullable=False, default=False)
    ml_anomaly_score = Column(Float, nullable=False, default=0.0)
    notes = Column(Text, nullable=True)
