export type ScenarioId =
  | "normal"
  | "high_temperature"
  | "high_vibration"
  | "abnormal_damage"
  | "manual_experiment";

export type HealthStatus = "Healthy" | "Warning" | "Abnormal";

export type ModuleKey =
  | "dashboard"
  | "materials"
  | "cad"
  | "workbench"
  | "behaviour"
  | "twin"
  | "monitoring"
  | "analytics"
  | "alerts";

export interface AbnormalZone {
  x_mm: number;
  y_mm: number;
  radius_mm: number;
  label: string;
}

export interface TelemetrySnapshot {
  run_id: number;
  tick: number;
  timestamp: string;
  scenario: ScenarioId;
  source_mode: "manual_experiment" | "scenario_simulation";
  experiment_name: string;
  measurement_source?: string;
  running: boolean;
  speed_hz: number;
  noise_scale: number;
  applied_force_n: number;
  temperature_c: number;
  vibration_rms_ms2: number;
  displacement_mm: number;
  thermal_expansion_mm: number;
  strain_ue: number;
  nominal_stress_mpa: number;
  health_status: HealthStatus;
  triggered_rules: string[];
  ml_is_anomaly: boolean;
  ml_label: "Normal" | "Anomaly" | "Not Run";
  ml_anomaly_score: number;
  ml_explanation: string;
  abnormal_zone: AbnormalZone | null;
  manual_config?: Record<string, any>;
  calculations?: Record<string, any>;
  step_deltas?: {
    delta_temp_c: number;
    delta_vib_ms2: number;
    delta_disp_mm: number;
  } | null;
  disclaimer: string;
}

export interface AlertRecord {
  id: number;
  run_id: number;
  timestamp: string;
  alert_type: string;
  severity: "Warning" | "Abnormal";
  scenario: string;
  health_status: HealthStatus;
  temperature_c: number;
  vibration_rms_ms2: number;
  displacement_mm: number;
  trigger_reason: string;
  ml_anomaly_score: number | null;
}

export interface DashboardResponse {
  latest: TelemetrySnapshot;
  summary: {
    simulation_runs: number;
    total_readings: number;
    detected_anomalies: number;
    saved_experiments: number;
    active_scenario: ScenarioId;
    source_mode: "manual_experiment" | "scenario_simulation";
    running: boolean;
  };
  recent_alerts: AlertRecord[];
}

export interface MaterialPropertyEntry {
  value: number | null;
  unit: string;
  verified: boolean;
  note: string;
}

export interface MaterialItem {
  id: string;
  name: string;
  role: string;
  used_in: string;
  selected: boolean;
  category: string;
  description: string;
  advantages: string[];
  limitations: string[];
  selection_decision: string;
  properties: Record<string, MaterialPropertyEntry>;
  source: string;
  source_url: string;
}

export interface ThresholdConfig {
  temp_warning_high_c: number;
  temp_abnormal_high_c: number;
  temp_warning_low_c: number;
  temp_abnormal_low_c: number;
  vibration_warning_ms2: number;
  vibration_abnormal_ms2: number;
  displacement_warning_mm: number;
  displacement_abnormal_mm: number;
}
