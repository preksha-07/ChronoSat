import React, { useEffect, useState } from "react";
import { api } from "../api/client";
import type { AlertRecord, TelemetrySnapshot } from "../types";
import { StatusBadge } from "../components/StatusBadge";

interface Props {
  snapshot: TelemetrySnapshot | null;
}

export const AlertsAndHistory: React.FC<Props> = ({ snapshot }) => {
  const [alerts, setAlerts] = useState<AlertRecord[]>([]);
  const [readings, setReadings] = useState<any[]>([]);
  const [severityFilter, setSeverityFilter] = useState("");
  const [sourceFilter, setSourceFilter] = useState("");

  useEffect(() => {
    api.getAlerts(100, severityFilter || undefined).then((res) => setAlerts(res.alerts));
    api.getSensorReadings(60).then((res) => setReadings([...res.readings].reverse()));
  }, [snapshot?.tick, severityFilter]);

  const filteredReadings = sourceFilter
    ? readings.filter((r) => r.source_mode === sourceFilter)
    : readings;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Structural Health Alerts */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
          <h2 className="card-title" style={{ margin: 0 }}>Structural Health &amp; Anomaly Alerts ({alerts.length})</h2>
          <label style={{ fontSize: "0.84rem" }}>
            Severity:{" "}
            <select value={severityFilter} onChange={(e) => setSeverityFilter(e.target.value)}>
              <option value="">All</option>
              <option value="Warning">Warning</option>
              <option value="Abnormal">Abnormal</option>
            </select>
          </label>
        </div>

        {alerts.length === 0 ? (
          <p style={{ color: "#64748b", fontSize: "0.86rem", margin: 0 }}>
            No structural alerts recorded.
          </p>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Date / Time (UTC)</th>
                  <th>Severity</th>
                  <th>Type</th>
                  <th>Source</th>
                  <th>Measurements</th>
                  <th>Reason</th>
                </tr>
              </thead>
              <tbody>
                {alerts.map((a) => (
                  <tr key={a.id}>
                    <td>#{a.id}</td>
                    <td style={{ fontSize: "0.78rem", whiteSpace: "nowrap" }}>
                      {a.timestamp.slice(0, 19).replace("T", " ")}
                    </td>
                    <td><StatusBadge status={a.severity} /></td>
                    <td><span className="badge badge-info">{a.alert_type}</span></td>
                    <td>{a.scenario}</td>
                    <td style={{ whiteSpace: "nowrap", fontSize: "0.82rem" }}>
                      {a.temperature_c.toFixed(1)} °C • {a.vibration_rms_ms2.toFixed(2)} m/s² •{" "}
                      {a.displacement_mm.toFixed(3)} mm
                    </td>
                    <td style={{ fontSize: "0.8rem" }}>{a.trigger_reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Unified Experiment & Measurement History */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
          <h2 className="card-title" style={{ margin: 0 }}>Experiment &amp; Measurement History ({filteredReadings.length})</h2>
          <label style={{ fontSize: "0.84rem" }}>
            Source:{" "}
            <select value={sourceFilter} onChange={(e) => setSourceFilter(e.target.value)}>
              <option value="">All</option>
              <option value="manual_experiment">Manual Investigation</option>
              <option value="scenario_simulation">Optional Scenario</option>
            </select>
          </label>
        </div>

        <div style={{ overflowX: "auto" }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Date / Time (UTC)</th>
                <th>Investigation</th>
                <th>Mode</th>
                <th>Temp (°C)</th>
                <th>Vib RMS (m/s²)</th>
                <th>Disp (mm)</th>
                <th>Rule Health</th>
                <th>ML Result</th>
              </tr>
            </thead>
            <tbody>
              {filteredReadings.map((r) => (
                <tr key={r.id}>
                  <td>#{r.id}</td>
                  <td style={{ fontSize: "0.78rem", whiteSpace: "nowrap" }}>
                    {r.timestamp.slice(0, 19).replace("T", " ")}
                  </td>
                  <td style={{ fontWeight: 600 }}>{r.experiment_name || r.scenario}</td>
                  <td>{r.source_mode === "manual_experiment" ? "Manual" : "Scenario"}</td>
                  <td>{r.temperature_c.toFixed(2)}</td>
                  <td>{r.vibration_rms_ms2.toFixed(3)}</td>
                  <td>{r.displacement_mm.toFixed(4)}</td>
                  <td><StatusBadge status={r.health_status} /></td>
                  <td><StatusBadge status={r.ml_is_anomaly ? "Anomaly" : "Normal"} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
