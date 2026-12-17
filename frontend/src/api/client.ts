import type {
  DashboardResponse,
  ScenarioId,
  TelemetrySnapshot,
  ThresholdConfig,
} from "../types";

const API_BASE = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options?.headers ?? {}) },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text || res.statusText}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getHealth: () => request<{ status: string; ml_model_trained: boolean }>("/health"),
  getDashboard: () => request<DashboardResponse>("/dashboard"),
  getMaterials: () => request<any>("/materials"),
  evaluateCalculations: (payload: Record<string, unknown>) =>
    request<any>("/calculations/evaluate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getScenarioCalculations: () => request<any>("/calculations/scenarios"),

  // Mode A: Manual Experiment Workbench
  applyExperiment: (payload: Record<string, unknown>) =>
    request<TelemetrySnapshot>("/experiments/apply", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateMeasurements: (payload: {
    measured_temp_c: number;
    measured_vib_ms2: number;
    measured_disp_mm: number;
    run_ml_now: boolean;
  }) =>
    request<TelemetrySnapshot>("/experiments/update-readings", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  saveExperiment: (name: string, notes = "") =>
    request<any>("/experiments/save", {
      method: "POST",
      body: JSON.stringify({ name, notes }),
    }),
  listExperiments: () => request<any>("/experiments"),
  deleteExperiment: (id: number) =>
    request<any>(`/experiments/${id}`, { method: "DELETE" }),

  // Mode B: Scenario Simulation
  startSimulation: () =>
    request<TelemetrySnapshot>("/simulation/start", { method: "POST" }),
  stopSimulation: () =>
    request<TelemetrySnapshot>("/simulation/stop", { method: "POST" }),
  stepSimulation: () =>
    request<TelemetrySnapshot>("/simulation/step", { method: "POST" }),
  resetSimulation: (clearHistory = false) =>
    request<TelemetrySnapshot>(
      `/simulation/reset?clear_history=${clearHistory ? "true" : "false"}`,
      { method: "POST" }
    ),
  setScenario: (scenario: Exclude<ScenarioId, "manual_experiment">) =>
    request<TelemetrySnapshot>("/simulation/scenario", {
      method: "POST",
      body: JSON.stringify({ scenario }),
    }),
  updateParams: (params: {
    speed_hz?: number;
    noise_scale?: number;
    applied_force_n?: number;
  }) =>
    request<any>("/simulation/params", {
      method: "POST",
      body: JSON.stringify(params),
    }),
  getScenarios: () => request<any>("/simulation/scenarios"),

  getSensorReadings: (limit = 80) =>
    request<{ latest: TelemetrySnapshot; count: number; readings: any[] }>(
      `/sensor/readings?limit=${limit}`
    ),
  getMonitoringStatus: () => request<any>("/monitoring/status"),
  updateThresholds: (thresholds: ThresholdConfig) =>
    request<any>("/monitoring/thresholds", {
      method: "PUT",
      body: JSON.stringify(thresholds),
    }),
  getMlAnomaly: () => request<any>("/ml/anomaly"),
  analyzeMlManual: (payload?: Record<string, unknown>) =>
    request<any>("/ml/analyze", {
      method: "POST",
      body: payload ? JSON.stringify(payload) : undefined,
    }),
  getAnalyticsHistory: (limit = 200, scenario?: string, sourceMode?: string) => {
    const params = new URLSearchParams({ limit: String(limit) });
    if (scenario) params.set("scenario", scenario);
    if (sourceMode) params.set("source_mode", sourceMode);
    return request<any>(`/analytics/history?${params.toString()}`);
  },
  getAlerts: (limit = 100, severity?: string) =>
    request<any>(
      `/alerts?limit=${limit}${severity ? `&severity=${severity}` : ""}`
    ),
  getSimulations: (limit = 50) => request<any>(`/simulations?limit=${limit}`),
};
