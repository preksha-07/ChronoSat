import React, { useEffect, useState } from "react";
import { ArrowRight, FlaskConical, Thermometer, Activity } from "lucide-react";
import { api } from "../api/client";
import type { DashboardResponse, ModuleKey } from "../types";
import { Panel3DViewer } from "../components/Panel3DViewer";
import { StatusBadge } from "../components/StatusBadge";

interface Props {
  dashboard: DashboardResponse | null;
  onNavigate: (m: ModuleKey) => void;
}

export const OverviewDashboard: React.FC<Props> = ({ dashboard, onNavigate }) => {
  const [savedExps, setSavedExps] = useState<any[]>([]);
  const latest = dashboard?.latest;
  const summary = dashboard?.summary;
  const recentAlerts = dashboard?.recent_alerts ?? [];

  useEffect(() => {
    api.listExperiments().then((res) => setSavedExps(res.experiments ?? [])).catch(() => {});
  }, [latest?.tick]);

  const latestSaved = savedExps[0] ?? null;
  const calc = latest?.calculations;
  const totalMassKg = calc?.formulas?.mass?.total_sandwich_mass_kg ?? 0.3802;
  const massSavings = calc?.formulas?.mass?.mass_savings_percent ?? 84.4;
  const faceAlloy = calc?.material_name ?? "Aluminium 6061-T6";

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Panel & Active Investigation Summary Bar */}
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div>
          <div style={{ fontSize: "0.98rem", fontWeight: 700, color: "#0f172a" }}>
            Lightweight Satellite Structural Panel — {calc?.inputs?.length_mm ?? 300} × {calc?.inputs?.width_mm ?? 200} × {calc?.inputs?.total_thickness_mm ?? 15} mm
          </div>
          <div style={{ fontSize: "0.83rem", color: "#475569", marginTop: 2 }}>
            <strong>Configuration:</strong> {faceAlloy} Face Sheets (2 × {calc?.inputs?.face_thickness_mm ?? 1} mm) + Al 5052-H39 Honeycomb Core ({calc?.inputs?.core_thickness_mm ?? 13} mm) •{" "}
            <strong>Active State:</strong> {latest?.experiment_name ?? "Initial Engineering Reference"}
            {latestSaved && <> • <strong>Latest Saved:</strong> {latestSaved.name}</>}
          </div>
        </div>
        <button className="btn btn-primary" onClick={() => onNavigate("workbench")}>
          <FlaskConical size={15} /> Engineering Workbench
        </button>
      </div>

      {/* 4 Core Engineering KPIs */}
      <div className="grid-4">
        <div className="card">
          <div className="kpi-label">Panel Mass</div>
          <div className="kpi-value">{totalMassKg.toFixed(4)} kg</div>
          <div className="kpi-sub">{massSavings}% mass reduction vs. solid plate</div>
        </div>

        <div className="card">
          <div className="kpi-label" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <Thermometer size={14} /> Thermal Response
          </div>
          <div className="kpi-value">{latest ? `${latest.temperature_c.toFixed(2)} °C` : "--"}</div>
          <div className="kpi-sub">
            ΔL: {latest ? `${latest.thermal_expansion_mm.toFixed(4)} mm` : "--"} •{" "}
            {latest ? `${latest.strain_ue.toFixed(1)} µε` : "--"}
          </div>
        </div>

        <div className="card">
          <div className="kpi-label" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <Activity size={14} /> Mechanical &amp; Vibration
          </div>
          <div className="kpi-value">{latest ? `${latest.nominal_stress_mpa.toFixed(2)} MPa` : "--"}</div>
          <div className="kpi-sub">
            RMS: {latest ? `${latest.vibration_rms_ms2.toFixed(2)} m/s²` : "--"} • Disp:{" "}
            {latest ? `${latest.displacement_mm.toFixed(4)} mm` : "--"}
          </div>
        </div>

        <div className="card">
          <div className="kpi-label">Health &amp; ML Status</div>
          <div style={{ display: "flex", gap: 6, margin: "8px 0", flexWrap: "wrap" }}>
            <StatusBadge status={latest?.health_status ?? "Healthy"} />
            <StatusBadge status={`ML: ${latest?.ml_label ?? "Normal"}`} />
          </div>
          <div className="kpi-sub">
            Saved Experiments: <strong>{summary?.saved_experiments ?? 0}</strong> • Anomalies:{" "}
            <strong>{summary?.detected_anomalies ?? 0}</strong>
          </div>
        </div>
      </div>

      {/* Compact 3D Preview + Recent Alerts */}
      <div className="grid-2">
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
            <h2 className="card-title" style={{ margin: 0 }}>3D Panel Preview</h2>
            <button className="btn" onClick={() => onNavigate("twin")}>
              Digital Twin <ArrowRight size={14} />
            </button>
          </div>
          <Panel3DViewer snapshot={latest ?? null} twinMode height={320} />
        </div>

        <div className="card" style={{ display: "flex", flexDirection: "column" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
            <h2 className="card-title" style={{ margin: 0 }}>Recent Structural Alerts</h2>
            <button className="btn" onClick={() => onNavigate("alerts")}>
              Alerts &amp; History <ArrowRight size={14} />
            </button>
          </div>

          {recentAlerts.length === 0 ? (
            <p style={{ color: "#64748b", fontSize: "0.88rem", margin: 0 }}>
              No alerts recorded. All active panel parameters are within configured thresholds.
            </p>
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Severity</th>
                    <th>Source</th>
                    <th>Measurements</th>
                    <th>Trigger</th>
                  </tr>
                </thead>
                <tbody>
                  {recentAlerts.map((a) => (
                    <tr key={a.id}>
                      <td><StatusBadge status={a.severity} /></td>
                      <td>{a.scenario}</td>
                      <td style={{ whiteSpace: "nowrap" }}>
                        {a.temperature_c.toFixed(1)} °C / {a.vibration_rms_ms2.toFixed(2)} m/s²
                      </td>
                      <td style={{ fontSize: "0.8rem" }}>{a.trigger_reason}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
