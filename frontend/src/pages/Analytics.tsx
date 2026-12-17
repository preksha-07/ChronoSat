import React, { useEffect, useState } from "react";
import { api } from "../api/client";
import type { TelemetrySnapshot } from "../types";
import { PlotlyChart } from "../components/PlotlyChart";
import { StatusBadge } from "../components/StatusBadge";

interface Props {
  snapshot: TelemetrySnapshot | null;
}

export const Analytics: React.FC<Props> = ({ snapshot }) => {
  const [data, setData] = useState<any>(null);
  const [scenarioFilter, setScenarioFilter] = useState<string>("");
  const [sourceFilter, setSourceFilter] = useState<string>("");

  const loadAnalytics = () => {
    api
      .getAnalyticsHistory(250, scenarioFilter || undefined, sourceFilter || undefined)
      .then(setData);
  };

  useEffect(() => {
    loadAnalytics();
  }, [snapshot?.tick, scenarioFilter, sourceFilter]);

  const history: any[] = data?.history ?? [];
  const summary: any[] = data?.scenario_summary ?? [];
  const savedExperiments: any[] = data?.saved_experiments ?? [];

  const healthNumeric = history.map((h) =>
    h.health_status === "Healthy" ? 0 : h.health_status === "Warning" ? 1 : 2
  );

  const comparisonRows = [
    ...savedExperiments.map((e) => ({
      label: `[Manual] ${e.name}`,
      temp: e.measured_temp_c,
      vib: e.measured_vib_ms2,
    })),
    ...summary
      .filter((s) => s.source_mode === "scenario_simulation")
      .map((s) => ({
        label: `[Scenario] ${s.scenario}`,
        temp: s.avg_temp_c,
        vib: s.avg_vib_ms2,
      })),
  ];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Filters Header */}
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div>
          <h2 className="card-title" style={{ margin: 0 }}>Experiment Comparison &amp; Historical Trends</h2>
          <div style={{ fontSize: "0.8rem", color: "#64748b" }}>
            Records: {data?.count ?? 0} • Saved Experiments: {savedExperiments.length}
          </div>
        </div>

        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
          <label style={{ fontSize: "0.82rem" }}>
            Source:{" "}
            <select value={sourceFilter} onChange={(e) => setSourceFilter(e.target.value)}>
              <option value="">All Sources</option>
              <option value="manual_experiment">Manual Engineering Experiments</option>
              <option value="scenario_simulation">Optional Scenario Tests</option>
            </select>
          </label>
          <label style={{ fontSize: "0.82rem" }}>
            Category:{" "}
            <select value={scenarioFilter} onChange={(e) => setScenarioFilter(e.target.value)}>
              <option value="">All</option>
              <option value="manual_experiment">manual_experiment</option>
              <option value="normal">normal</option>
              <option value="high_temperature">high_temperature</option>
              <option value="high_vibration">high_vibration</option>
              <option value="abnormal_damage">abnormal_damage</option>
            </select>
          </label>
        </div>
      </div>

      {/* Saved Engineering Experiments & Comparison */}
      <div className="grid-2">
        <div className="card">
          <h2 className="card-title">Saved Engineering Experiments ({savedExperiments.length})</h2>
          {savedExperiments.length === 0 ? (
            <p style={{ color: "#64748b", fontSize: "0.85rem", margin: 0 }}>
              No saved experiments yet. Save experiments in the Engineering Workbench to compare results.
            </p>
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Operating (T / Force)</th>
                    <th>Measured (T / Vib / Disp)</th>
                    <th>Health</th>
                    <th>ML</th>
                  </tr>
                </thead>
                <tbody>
                  {savedExperiments.map((e) => (
                    <tr key={e.id}>
                      <td style={{ fontWeight: 700 }}>{e.name}</td>
                      <td>{e.panel_temp_c} °C / {e.applied_force_n} N</td>
                      <td>{e.measured_temp_c.toFixed(1)} °C / {e.measured_vib_ms2.toFixed(2)} m/s² / {e.measured_disp_mm.toFixed(3)} mm</td>
                      <td><StatusBadge status={e.health_status} /></td>
                      <td><StatusBadge status={e.ml_is_anomaly ? "Anomaly" : "Normal"} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="card">
          <h2 className="card-title">Experiment Comparison</h2>
          {comparisonRows.length < 2 ? (
            <p style={{ color: "#64748b", fontSize: "0.85rem", margin: 0 }}>
              At least 2 saved experiments or scenario groups are required for comparison.
            </p>
          ) : (
            <PlotlyChart
              height={260}
              data={[
                {
                  type: "bar",
                  name: "Temperature (°C)",
                  x: comparisonRows.map((r) => r.label),
                  y: comparisonRows.map((r) => r.temp),
                  marker: { color: "#dc2626" },
                },
                {
                  type: "bar",
                  name: "Vibration RMS ×10 (m/s²×10)",
                  x: comparisonRows.map((r) => r.label),
                  y: comparisonRows.map((r) => r.vib * 10),
                  marker: { color: "#2563eb" },
                },
              ]}
              layout={{ barmode: "group", margin: { t: 20, r: 16, b: 68, l: 48 } }}
            />
          )}
        </div>
      </div>

      {/* Historical Trends (only render plots when >= 2 records exist) */}
      {history.length < 2 ? (
        <div className="card">
          <h2 className="card-title">Historical Trends</h2>
          <p style={{ color: "#64748b", fontSize: "0.86rem", margin: 0 }}>
            At least 2 recorded measurements are required to display temperature, vibration, displacement, and
            health trends. Apply additional parameters in the Engineering Workbench to build a history.
          </p>
        </div>
      ) : (
        <div className="grid-2">
          <div className="card">
            <h3 className="card-title">Temperature Trend (°C)</h3>
            <PlotlyChart
              height={250}
              data={[
                {
                  type: "scatter",
                  mode: "lines+markers",
                  name: "Temperature (°C)",
                  x: history.map((h) => h.id),
                  y: history.map((h) => h.temperature_c),
                  text: history.map((h) => h.experiment_name),
                  line: { color: "#dc2626", width: 2 },
                  marker: { size: 4 },
                },
              ]}
              layout={{ xaxis: { title: { text: "Record Index" } }, yaxis: { title: { text: "°C" } } }}
            />
          </div>

          <div className="card">
            <h3 className="card-title">Vibration RMS Trend (m/s²)</h3>
            <PlotlyChart
              height={250}
              data={[
                {
                  type: "scatter",
                  mode: "lines+markers",
                  name: "Vibration RMS (m/s²)",
                  x: history.map((h) => h.id),
                  y: history.map((h) => h.vibration_rms_ms2),
                  text: history.map((h) => h.experiment_name),
                  line: { color: "#2563eb", width: 2 },
                  marker: { size: 4 },
                },
              ]}
              layout={{ xaxis: { title: { text: "Record Index" } }, yaxis: { title: { text: "m/s²" } } }}
            />
          </div>

          <div className="card">
            <h3 className="card-title">Displacement Trend (mm)</h3>
            <PlotlyChart
              height={250}
              data={[
                {
                  type: "scatter",
                  mode: "lines+markers",
                  name: "Displacement (mm)",
                  x: history.map((h) => h.id),
                  y: history.map((h) => h.displacement_mm),
                  text: history.map((h) => h.experiment_name),
                  line: { color: "#0d9488", width: 2 },
                  marker: { size: 4 },
                },
              ]}
              layout={{ xaxis: { title: { text: "Record Index" } }, yaxis: { title: { text: "mm" } } }}
            />
          </div>

          <div className="card">
            <h3 className="card-title">Health Status &amp; Isolation Forest Score History</h3>
            <PlotlyChart
              height={250}
              data={[
                {
                  type: "scatter",
                  mode: "lines+markers",
                  name: "Rule Health (0=Healthy, 1=Warn, 2=Abnormal)",
                  x: history.map((h) => h.id),
                  y: healthNumeric,
                  line: { color: "#f59e0b" },
                },
                {
                  type: "scatter",
                  mode: "markers",
                  name: "ML Score",
                  x: history.map((h) => h.id),
                  y: history.map((h) => h.ml_anomaly_score),
                  yaxis: "y2",
                  marker: {
                    color: history.map((h) => (h.ml_is_anomaly ? "#dc2626" : "#16a34a")),
                    size: 6,
                  },
                },
              ]}
              layout={{
                xaxis: { title: { text: "Record Index" } },
                yaxis: { title: { text: "Rule State" }, range: [-0.2, 2.3] },
                yaxis2: { title: { text: "ML Score" }, overlaying: "y", side: "right" },
                legend: { orientation: "h", y: 1.18 },
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
};
