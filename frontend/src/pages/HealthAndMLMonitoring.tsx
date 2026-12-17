import React, { useEffect, useState } from "react";
import { Cpu, SlidersHorizontal } from "lucide-react";
import { api } from "../api/client";
import type { TelemetrySnapshot, ThresholdConfig } from "../types";
import { StatusBadge } from "../components/StatusBadge";
import { PlotlyChart } from "../components/PlotlyChart";

interface Props {
  snapshot: TelemetrySnapshot | null;
  onRefresh: () => void;
}

export const HealthAndMLMonitoring: React.FC<Props> = ({ snapshot, onRefresh }) => {
  const [monitoring, setMonitoring] = useState<any>(null);
  const [mlData, setMlData] = useState<any>(null);
  const [thresholds, setThresholds] = useState<ThresholdConfig | null>(null);
  const [showThresholdEditor, setShowThresholdEditor] = useState(false);
  const [saveMsg, setSaveMsg] = useState<string | null>(null);
  const [errMsg, setErrMsg] = useState<string | null>(null);
  const [mlBusy, setMlBusy] = useState(false);

  const loadData = () => {
    api.getMonitoringStatus().then((res) => {
      setMonitoring(res);
      setThresholds((prev) => prev ?? res.thresholds);
    });
    api.getMlAnomaly().then(setMlData);
  };

  useEffect(() => {
    loadData();
  }, [snapshot?.tick]);

  const handleSaveThresholds = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!thresholds) return;
    setSaveMsg(null);
    setErrMsg(null);
    try {
      await api.updateThresholds(thresholds);
      setSaveMsg("Thresholds updated.");
      loadData();
      onRefresh();
    } catch (err: any) {
      setErrMsg(err.message);
    }
  };

  const handleManualMl = async () => {
    setMlBusy(true);
    try {
      await api.analyzeMlManual();
      loadData();
      onRefresh();
    } finally {
      setMlBusy(false);
    }
  };

  const ruleRes = monitoring?.rule_based;
  const mlRes = mlData?.result;

  return (
    <div style={{ display: "grid", gap: 16 }} className="grid-2">
      {/* A. Rule-Based Monitoring */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
          <h2 className="card-title" style={{ margin: 0 }}>Rule-Based Structural Health</h2>
          <StatusBadge status={ruleRes?.health_status ?? "Healthy"} />
        </div>

        {snapshot && (
          <div style={{ fontSize: "0.82rem", background: "#f8fafc", padding: "8px 10px", borderRadius: 8, marginBottom: 10 }}>
            <strong>Evaluated Measurements:</strong> Temp {snapshot.temperature_c.toFixed(2)} °C • Vibration{" "}
            {snapshot.vibration_rms_ms2.toFixed(3)} m/s² • Displacement {snapshot.displacement_mm.toFixed(4)} mm
          </div>
        )}

        <p style={{ fontSize: "0.85rem", color: "#334155", margin: "0 0 10px" }}>
          <strong>Status Reason:</strong> {ruleRes?.summary ?? "Evaluating..."}
        </p>

        {ruleRes?.triggered_rules?.length > 0 && (
          <ul style={{ paddingLeft: 18, fontSize: "0.83rem", color: "#b91c1c", marginTop: 0 }}>
            {ruleRes.triggered_rules.map((r: string, i: number) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
        )}

        {thresholds && (
          <div style={{ marginTop: 10 }}>
            <div style={{ fontSize: "0.8rem", color: "#475569", marginBottom: 8 }}>
              <strong>Active Thresholds:</strong> Temp [{thresholds.temp_warning_low_c}..{thresholds.temp_warning_high_c} °C warn,{" "}
              {thresholds.temp_abnormal_low_c}..{thresholds.temp_abnormal_high_c} °C abnormal] • Vib [{thresholds.vibration_warning_ms2}/
              {thresholds.vibration_abnormal_ms2} m/s²] • Disp [{thresholds.displacement_warning_mm}/
              {thresholds.displacement_abnormal_mm} mm]
            </div>

            <button type="button" className="btn" onClick={() => setShowThresholdEditor((v) => !v)}>
              <SlidersHorizontal size={14} /> {showThresholdEditor ? "Hide Threshold Editor" : "Configure Thresholds"}
            </button>

            {showThresholdEditor && (
              <form onSubmit={handleSaveThresholds} style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 12 }}>
                <div className="grid-2">
                  <label style={{ fontSize: "0.78rem" }}>
                    Temp Warning High (°C)
                    <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={thresholds.temp_warning_high_c}
                      onChange={(e) => setThresholds({ ...thresholds, temp_warning_high_c: Number(e.target.value) })} />
                  </label>
                  <label style={{ fontSize: "0.78rem" }}>
                    Temp Abnormal High (°C)
                    <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={thresholds.temp_abnormal_high_c}
                      onChange={(e) => setThresholds({ ...thresholds, temp_abnormal_high_c: Number(e.target.value) })} />
                  </label>
                  <label style={{ fontSize: "0.78rem" }}>
                    Temp Warning Low (°C)
                    <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={thresholds.temp_warning_low_c}
                      onChange={(e) => setThresholds({ ...thresholds, temp_warning_low_c: Number(e.target.value) })} />
                  </label>
                  <label style={{ fontSize: "0.78rem" }}>
                    Temp Abnormal Low (°C)
                    <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={thresholds.temp_abnormal_low_c}
                      onChange={(e) => setThresholds({ ...thresholds, temp_abnormal_low_c: Number(e.target.value) })} />
                  </label>
                  <label style={{ fontSize: "0.78rem" }}>
                    Vibration Warning (m/s²)
                    <input type="number" step="0.5" style={{ width: "100%", marginTop: 3 }} value={thresholds.vibration_warning_ms2}
                      onChange={(e) => setThresholds({ ...thresholds, vibration_warning_ms2: Number(e.target.value) })} />
                  </label>
                  <label style={{ fontSize: "0.78rem" }}>
                    Vibration Abnormal (m/s²)
                    <input type="number" step="0.5" style={{ width: "100%", marginTop: 3 }} value={thresholds.vibration_abnormal_ms2}
                      onChange={(e) => setThresholds({ ...thresholds, vibration_abnormal_ms2: Number(e.target.value) })} />
                  </label>
                  <label style={{ fontSize: "0.78rem" }}>
                    Displacement Warning (mm)
                    <input type="number" step="0.05" style={{ width: "100%", marginTop: 3 }} value={thresholds.displacement_warning_mm}
                      onChange={(e) => setThresholds({ ...thresholds, displacement_warning_mm: Number(e.target.value) })} />
                  </label>
                  <label style={{ fontSize: "0.78rem" }}>
                    Displacement Abnormal (mm)
                    <input type="number" step="0.05" style={{ width: "100%", marginTop: 3 }} value={thresholds.displacement_abnormal_mm}
                      onChange={(e) => setThresholds({ ...thresholds, displacement_abnormal_mm: Number(e.target.value) })} />
                  </label>
                </div>
                {saveMsg && <div style={{ color: "#15803d", fontSize: "0.8rem" }}>{saveMsg}</div>}
                {errMsg && <div style={{ color: "#b91c1c", fontSize: "0.8rem" }}>{errMsg}</div>}
                <button type="submit" className="btn btn-primary" style={{ alignSelf: "flex-start" }}>
                  Save Thresholds
                </button>
              </form>
            )}
          </div>
        )}
      </div>

      {/* B. Isolation Forest ML Anomaly Detection */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
          <h2 className="card-title" style={{ margin: 0 }}>Isolation Forest Anomaly Detection</h2>
          <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
            <button className="btn" onClick={handleManualMl} disabled={mlBusy}>
              <Cpu size={14} /> Run Anomaly Analysis
            </button>
            <StatusBadge status={mlRes?.label ?? "Normal"} />
          </div>
        </div>

        {mlData?.latest_reading && (
          <div style={{ fontSize: "0.8rem", background: "#f8fafc", padding: "8px 10px", borderRadius: 8, marginBottom: 10 }}>
            <strong>Features ({mlData.latest_reading.experiment_name}):</strong>{" "}
            T={mlData.latest_reading.temperature_c.toFixed(1)} °C, Vib={mlData.latest_reading.vibration_rms_ms2.toFixed(2)} m/s²,{" "}
            Disp={mlData.latest_reading.displacement_mm.toFixed(3)} mm, Strain={mlData.latest_reading.strain_ue.toFixed(0)} µε,{" "}
            Stress={mlData.latest_reading.nominal_stress_mpa.toFixed(2)} MPa
          </div>
        )}

        {mlRes && (
          <>
            <div style={{ display: "flex", gap: 24, marginBottom: 8 }}>
              <div>
                <div className="kpi-label">Decision Score</div>
                <div className="kpi-value" style={{ fontSize: "1.25rem" }}>{mlRes.anomaly_score}</div>
              </div>
              <div>
                <div className="kpi-label">Result</div>
                <div className="kpi-value" style={{ fontSize: "1.25rem" }}>{mlRes.label}</div>
              </div>
            </div>

            <p style={{ fontSize: "0.84rem", color: "#334155", margin: "0 0 8px" }}>{mlRes.explanation}</p>

            <PlotlyChart
              height={225}
              data={[
                {
                  type: "bar",
                  x: mlRes.feature_contributions.map((f: any) => f.feature),
                  y: mlRes.feature_contributions.map((f: any) => f.z_score),
                  marker: {
                    color: mlRes.feature_contributions.map((f: any) =>
                      Math.abs(f.z_score) > 3 ? "#dc2626" : "#2563eb"
                    ),
                  },
                },
              ]}
              layout={{
                yaxis: { title: { text: "Deviation Z-Score (σ)" } },
                margin: { t: 14, r: 14, b: 56, l: 46 },
              }}
            />

            <div style={{ fontSize: "0.76rem", color: "#64748b", marginTop: 6 }}>
              Note: Isolation Forest detects statistical multi-feature outliers relative to simulated normal baseline; an anomaly is not proof of physical damage.
            </div>
          </>
        )}
      </div>
    </div>
  );
};
