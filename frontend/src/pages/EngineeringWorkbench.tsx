import React, { useEffect, useState } from "react";
import { FlaskConical, Save, Cpu, RefreshCw, Trash2, ChevronDown, ChevronUp, Play, Pause, StepForward, RotateCcw } from "lucide-react";
import { api } from "../api/client";
import type { ScenarioId, TelemetrySnapshot } from "../types";
import { StatusBadge } from "../components/StatusBadge";

interface Props {
  snapshot: TelemetrySnapshot | null;
  onRefresh: () => void;
}

const DEFAULT_INPUTS = {
  experiment_name: "Thermal-Axial Investigation 1",
  material_id: "al_6061_t6",
  ambient_temp_c: 20,
  panel_temp_c: 80,
  length_mm: 300,
  width_mm: 200,
  face_thickness_mm: 1.0,
  core_thickness_mm: 13.0,
  applied_force_n: 500,
  custom_area_enabled: false,
  applied_area_mm2: 400,
  vibration_accel_ms2: 5.0,
  vibration_freq_hz: 45,
  measurement_override: false,
  measured_temp_c: 80,
  measured_vib_ms2: 5.0,
  measured_disp_mm: 0.65,
  run_ml_now: true,
  notes: "",
};

export const EngineeringWorkbench: React.FC<Props> = ({ snapshot, onRefresh }) => {
  const [form, setForm] = useState(DEFAULT_INPUTS);
  const [savedExperiments, setSavedExperiments] = useState<any[]>([]);
  const [showScenarioTool, setShowScenarioTool] = useState(false);
  const [scenariosInfo, setScenariosInfo] = useState<any>(null);
  const [speedHz, setSpeedHz] = useState(1.0);
  const [noiseScale, setNoiseScale] = useState(1.0);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [errMsg, setErrMsg] = useState<string | null>(null);

  const loadData = () => {
    api.listExperiments().then((res) => setSavedExperiments(res.experiments ?? []));
    api.getScenarios().then((res) => {
      setScenariosInfo(res.scenarios);
      setSpeedHz(res.speed_hz);
      setNoiseScale(res.noise_scale);
    });
  };

  useEffect(() => {
    loadData();
  }, []);

  const deltaTC = form.panel_temp_c - form.ambient_temp_c;
  const autoAreaMm2 = 2 * form.width_mm * form.face_thickness_mm;

  const handleApply = async () => {
    setBusy(true);
    setErrMsg(null);
    setFeedback(null);
    try {
      const res = await api.applyExperiment({
        experiment_name: form.experiment_name.trim() || "Manual Engineering Investigation",
        material_id: form.material_id,
        ambient_temp_c: form.ambient_temp_c,
        panel_temp_c: form.panel_temp_c,
        length_mm: form.length_mm,
        width_mm: form.width_mm,
        face_thickness_mm: form.face_thickness_mm,
        core_thickness_mm: form.core_thickness_mm,
        applied_force_n: form.applied_force_n,
        applied_area_m2: form.custom_area_enabled ? form.applied_area_mm2 / 1e6 : null,
        vibration_accel_ms2: form.vibration_accel_ms2,
        vibration_freq_hz: form.vibration_freq_hz,
        measurement_override: form.measurement_override,
        measured_temp_c: form.measurement_override ? form.measured_temp_c : null,
        measured_vib_ms2: form.measurement_override ? form.measured_vib_ms2 : null,
        measured_disp_mm: form.measurement_override ? form.measured_disp_mm : null,
        run_ml_now: form.run_ml_now,
        notes: form.notes,
      });
      setFeedback(
        `Applied "${res.experiment_name}": ΔL = ${res.thermal_expansion_mm.toFixed(4)} mm, ` +
        `Stress = ${res.nominal_stress_mpa.toFixed(2)} MPa, Health = ${res.health_status}, ML = ${res.ml_label}.`
      );
      onRefresh();
    } catch (e: any) {
      setErrMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  const handleUpdateMeasurements = async () => {
    setBusy(true);
    setErrMsg(null);
    setFeedback(null);
    try {
      setForm((f) => ({ ...f, measurement_override: true }));
      const res = await api.updateMeasurements({
        measured_temp_c: form.measured_temp_c,
        measured_vib_ms2: form.measured_vib_ms2,
        measured_disp_mm: form.measured_disp_mm,
        run_ml_now: form.run_ml_now,
      });
      setFeedback(
        `Updated measurements (${res.temperature_c.toFixed(1)} °C, ` +
        `${res.vibration_rms_ms2.toFixed(2)} m/s², ${res.displacement_mm.toFixed(3)} mm) → ` +
        `Health: ${res.health_status}, ML: ${res.ml_label}.`
      );
      onRefresh();
    } catch (e: any) {
      setErrMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  const handleRunMl = async () => {
    setBusy(true);
    setErrMsg(null);
    try {
      const res = await api.analyzeMlManual();
      setFeedback(`Isolation Forest: ${res.result.label} (score ${res.result.anomaly_score}).`);
      onRefresh();
    } catch (e: any) {
      setErrMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  const handleSave = async () => {
    setBusy(true);
    setErrMsg(null);
    try {
      const saved = await api.saveExperiment(
        form.experiment_name.trim() || `Experiment ${savedExperiments.length + 1}`,
        form.notes
      );
      setFeedback(`Saved experiment "${saved.name}" (#${saved.id}).`);
      loadData();
      onRefresh();
    } catch (e: any) {
      setErrMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  const handleLoadSaved = (exp: any) => {
    setForm({
      experiment_name: exp.name,
      material_id: exp.material_id,
      ambient_temp_c: exp.ambient_temp_c,
      panel_temp_c: exp.panel_temp_c,
      length_mm: exp.length_mm,
      width_mm: exp.width_mm,
      face_thickness_mm: exp.face_thickness_mm,
      core_thickness_mm: exp.core_thickness_mm,
      applied_force_n: exp.applied_force_n,
      custom_area_enabled: false,
      applied_area_mm2: Math.round(exp.applied_area_m2 * 1e6),
      vibration_accel_ms2: exp.vibration_accel_ms2,
      vibration_freq_hz: exp.vibration_freq_hz,
      measurement_override: exp.measurement_override,
      measured_temp_c: exp.measured_temp_c,
      measured_vib_ms2: exp.measured_vib_ms2,
      measured_disp_mm: exp.measured_disp_mm,
      run_ml_now: true,
      notes: exp.notes ?? "",
    });
    setFeedback(`Loaded "${exp.name}". Click "Calculate & Apply" to activate.`);
  };

  const runScenarioAction = async (fn: () => Promise<any>) => {
    setBusy(true);
    setErrMsg(null);
    try {
      await fn();
      onRefresh();
    } catch (e: any) {
      setErrMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  const scenarioKeys: Exclude<ScenarioId, "manual_experiment">[] = [
    "normal",
    "high_temperature",
    "high_vibration",
    "abnormal_damage",
  ];
  const selectedScenarioKey: Exclude<ScenarioId, "manual_experiment"> =
    snapshot?.scenario && snapshot.scenario !== "manual_experiment"
      ? snapshot.scenario
      : "normal";

  const calc = snapshot?.calculations;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {feedback && <div className="notice-banner" style={{ marginBottom: 0 }}>{feedback}</div>}
      {errMsg && <div className="warning-banner">{errMsg}</div>}

      <div className="grid-2">
        {/* Operating Conditions (User Inputs) */}
        <div className="card">
          <h2 className="card-title">Operating Conditions &amp; Panel Inputs</h2>
          <div className="grid-2" style={{ gap: 10 }}>
            <label style={{ fontSize: "0.8rem" }}>
              Experiment Name
              <input type="text" style={{ width: "100%", marginTop: 3 }} value={form.experiment_name}
                onChange={(e) => setForm({ ...form, experiment_name: e.target.value })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Face Sheet Material
              <select style={{ width: "100%", marginTop: 3 }} value={form.material_id}
                onChange={(e) => setForm({ ...form, material_id: e.target.value })}>
                <option value="al_6061_t6">Aluminium 6061-T6 (Selected)</option>
                <option value="al_5052_h32">Aluminium 5052-H32 (Alternative)</option>
              </select>
            </label>

            <label style={{ fontSize: "0.8rem" }}>
              Length L (mm)
              <input type="number" min={20} style={{ width: "100%", marginTop: 3 }} value={form.length_mm}
                onChange={(e) => setForm({ ...form, length_mm: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Width W (mm)
              <input type="number" min={20} style={{ width: "100%", marginTop: 3 }} value={form.width_mm}
                onChange={(e) => setForm({ ...form, width_mm: Number(e.target.value) })} />
            </label>

            <label style={{ fontSize: "0.8rem" }}>
              Face Sheet Thickness (mm)
              <input type="number" step="0.2" min={0.2} style={{ width: "100%", marginTop: 3 }} value={form.face_thickness_mm}
                onChange={(e) => setForm({ ...form, face_thickness_mm: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Honeycomb Core Height (mm)
              <input type="number" step="1" min={2} style={{ width: "100%", marginTop: 3 }} value={form.core_thickness_mm}
                onChange={(e) => setForm({ ...form, core_thickness_mm: Number(e.target.value) })} />
            </label>

            <label style={{ fontSize: "0.8rem" }}>
              Ambient Temp (°C)
              <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={form.ambient_temp_c}
                onChange={(e) => setForm({ ...form, ambient_temp_c: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Panel Temp (°C) — ΔT = {deltaTC >= 0 ? "+" : ""}{deltaTC.toFixed(1)} °C
              <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={form.panel_temp_c}
                onChange={(e) => setForm({ ...form, panel_temp_c: Number(e.target.value) })} />
            </label>

            <label style={{ fontSize: "0.8rem" }}>
              Applied Axial Force (N)
              <input type="number" step="50" min={0} style={{ width: "100%", marginTop: 3 }} value={form.applied_force_n}
                onChange={(e) => setForm({ ...form, applied_force_n: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Cross-Sectional Area (mm²)
              <input type="number" step="10" min={1} disabled={!form.custom_area_enabled}
                style={{ width: "100%", marginTop: 3 }}
                value={form.custom_area_enabled ? form.applied_area_mm2 : autoAreaMm2}
                onChange={(e) => setForm({ ...form, applied_area_mm2: Number(e.target.value) })} />
            </label>

            <label style={{ gridColumn: "1 / -1", fontSize: "0.78rem", display: "flex", alignItems: "center", gap: 6 }}>
              <input type="checkbox" checked={form.custom_area_enabled}
                onChange={(e) => setForm({ ...form, custom_area_enabled: e.target.checked })} />
              Override default two-skin area (2 × W × t_f = {autoAreaMm2.toFixed(0)} mm²)
            </label>

            <label style={{ fontSize: "0.8rem" }}>
              Vibration Input (m/s²)
              <input type="number" step="0.5" min={0} style={{ width: "100%", marginTop: 3 }} value={form.vibration_accel_ms2}
                onChange={(e) => setForm({ ...form, vibration_accel_ms2: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Excitation Frequency (Hz)
              <input type="number" step="5" min={1} max={500} style={{ width: "100%", marginTop: 3 }} value={form.vibration_freq_hz}
                onChange={(e) => setForm({ ...form, vibration_freq_hz: Number(e.target.value) })} />
            </label>
          </div>
        </div>

        {/* Simulated Sensor Measurements + Actions */}
        <div className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div>
            <h2 className="card-title">Simulated Sensor Measurements (Monitoring Inputs)</h2>

            <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.84rem", fontWeight: 600, marginBottom: 12 }}>
              <input type="checkbox" checked={form.measurement_override}
                onChange={(e) => setForm({ ...form, measurement_override: e.target.checked })} />
              Override model-derived measurements manually
            </label>

            <div className="grid-3" style={{ gap: 10 }}>
              <label style={{ fontSize: "0.8rem" }}>
                Temp (°C)
                <input type="number" step="0.5" disabled={!form.measurement_override}
                  style={{ width: "100%", marginTop: 3 }} value={form.measured_temp_c}
                  onChange={(e) => setForm({ ...form, measured_temp_c: Number(e.target.value) })} />
              </label>
              <label style={{ fontSize: "0.8rem" }}>
                Vibration (m/s²)
                <input type="number" step="0.2" min={0} disabled={!form.measurement_override}
                  style={{ width: "100%", marginTop: 3 }} value={form.measured_vib_ms2}
                  onChange={(e) => setForm({ ...form, measured_vib_ms2: Number(e.target.value) })} />
              </label>
              <label style={{ fontSize: "0.8rem" }}>
                Displacement (mm)
                <input type="number" step="0.05" min={0} disabled={!form.measurement_override}
                  style={{ width: "100%", marginTop: 3 }} value={form.measured_disp_mm}
                  onChange={(e) => setForm({ ...form, measured_disp_mm: Number(e.target.value) })} />
              </label>
            </div>

            <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.82rem", marginTop: 12 }}>
              <input type="checkbox" checked={form.run_ml_now}
                onChange={(e) => setForm({ ...form, run_ml_now: e.target.checked })} />
              Run Isolation Forest check on apply
            </label>

            <label style={{ display: "block", fontSize: "0.8rem", marginTop: 12 }}>
              Investigation Notes
              <input type="text" placeholder="Optional notes saved with experiment"
                style={{ width: "100%", marginTop: 3 }} value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })} />
            </label>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 16 }}>
            <button className="btn btn-primary" onClick={handleApply} disabled={busy}>
              <FlaskConical size={15} /> Calculate &amp; Apply
            </button>
            <button className="btn" onClick={handleUpdateMeasurements} disabled={busy}>
              <RefreshCw size={15} /> Update Measurements
            </button>
            <button className="btn" onClick={handleRunMl} disabled={busy}>
              <Cpu size={15} /> Run ML Analysis
            </button>
            <button className="btn" onClick={handleSave} disabled={busy}>
              <Save size={15} /> Save Experiment
            </button>
            <button className="btn" onClick={() => setForm(DEFAULT_INPUTS)} disabled={busy}>
              Reset Inputs
            </button>
          </div>
        </div>
      </div>

      {/* Clear 3-Column Distinction */}
      {snapshot && (
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10, flexWrap: "wrap", gap: 8 }}>
            <h2 className="card-title" style={{ margin: 0 }}>
              Active Results — {snapshot.experiment_name}
            </h2>
            <div style={{ display: "flex", gap: 8 }}>
              <StatusBadge status={snapshot.health_status} />
              <StatusBadge status={`ML: ${snapshot.ml_label}`} />
            </div>
          </div>

          <div className="grid-3">
            <div style={{ background: "#f8fafc", padding: 11, borderRadius: 8 }}>
              <div className="kpi-label">A. User Operating Inputs</div>
              <ul style={{ margin: "6px 0 0", paddingLeft: 16, fontSize: "0.83rem" }}>
                <li>Material: <strong>{calc?.material_name ?? "Aluminium 6061-T6"}</strong></li>
                <li>Geometry: <strong>{calc?.inputs?.length_mm ?? 300} × {calc?.inputs?.width_mm ?? 200} × {calc?.inputs?.total_thickness_mm ?? 15} mm</strong></li>
                <li>Temp: <strong>{calc?.inputs?.temperature_c ?? snapshot.temperature_c} °C</strong> (ΔT = {calc?.inputs?.delta_t_c ?? 0} °C)</li>
                <li>Force: <strong>{calc?.inputs?.applied_force_n ?? snapshot.applied_force_n} N</strong></li>
              </ul>
            </div>

            <div style={{ background: "#eff6ff", padding: 11, borderRadius: 8 }}>
              <div className="kpi-label">B. Calculated Outputs</div>
              <ul style={{ margin: "6px 0 0", paddingLeft: 16, fontSize: "0.83rem" }}>
                <li>Thermal Expansion ΔL: <strong>{snapshot.thermal_expansion_mm.toFixed(4)} mm</strong></li>
                <li>Nominal Stress (σ = F/A): <strong>{snapshot.nominal_stress_mpa.toFixed(3)} MPa</strong></li>
                <li>Thermal Strain: <strong>{snapshot.strain_ue.toFixed(1)} µε</strong></li>
                <li>Sandwich Mass: <strong>{calc?.formulas?.mass?.total_sandwich_mass_kg ?? 0.3802} kg</strong></li>
              </ul>
            </div>

            <div style={{ background: "#f8fafc", padding: 11, borderRadius: 8 }}>
              <div className="kpi-label">C. Simulated Measurements &amp; Monitoring</div>
              <ul style={{ margin: "6px 0 0", paddingLeft: 16, fontSize: "0.83rem" }}>
                <li>Source: <strong>{snapshot.measurement_source ?? "Model-Derived"}</strong></li>
                <li>Temp / Vib: <strong>{snapshot.temperature_c.toFixed(1)} °C / {snapshot.vibration_rms_ms2.toFixed(2)} m/s²</strong></li>
                <li>Displacement: <strong>{snapshot.displacement_mm.toFixed(4)} mm</strong></li>
                <li>Rule Health: <strong>{snapshot.health_status}</strong> • ML Score: <strong>{snapshot.ml_anomaly_score}</strong></li>
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Saved Engineering Experiments */}
      <div className="card">
        <h2 className="card-title">Saved Experiments ({savedExperiments.length})</h2>
        {savedExperiments.length === 0 ? (
          <p style={{ color: "#64748b", fontSize: "0.85rem", margin: 0 }}>
            No saved experiments yet. Save an investigation above to load or compare it in Analytics.
          </p>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Material</th>
                  <th>Inputs (T / Force / Vib)</th>
                  <th>Outputs (ΔL / Stress)</th>
                  <th>Health / ML</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {savedExperiments.map((e) => (
                  <tr key={e.id}>
                    <td style={{ fontWeight: 600 }}>{e.name}</td>
                    <td>{e.material_id}</td>
                    <td>{e.panel_temp_c} °C / {e.applied_force_n} N / {e.vibration_accel_ms2} m/s²</td>
                    <td>{e.thermal_expansion_mm.toFixed(4)} mm / {e.nominal_stress_mpa.toFixed(2)} MPa</td>
                    <td>
                      <div style={{ display: "flex", gap: 6 }}>
                        <StatusBadge status={e.health_status} />
                        <StatusBadge status={e.ml_is_anomaly ? "Anomaly" : "Normal"} />
                      </div>
                    </td>
                    <td style={{ display: "flex", gap: 6 }}>
                      <button className="btn" style={{ padding: "4px 8px", fontSize: "0.78rem" }} onClick={() => handleLoadSaved(e)}>
                        Load
                      </button>
                      <button className="btn" style={{ padding: "4px 8px" }}
                        onClick={async () => { await api.deleteExperiment(e.id); loadData(); }}>
                        <Trash2 size={14} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Optional Secondary Tool: Simulation and Scenario Testing */}
      <div className="card" style={{ borderColor: "#cbd5e1", background: "#f8fafc" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", cursor: "pointer" }}
          onClick={() => setShowScenarioTool((v) => !v)}>
          <div>
            <h2 className="card-title" style={{ margin: 0 }}>Simulation and Scenario Testing (Optional)</h2>
            <div style={{ fontSize: "0.79rem", color: "#64748b" }}>
              Optional time-series demonstration across predefined reference profiles.
            </div>
          </div>
          <button type="button" className="btn">
            {showScenarioTool ? <><ChevronUp size={15} /> Hide</> : <><ChevronDown size={15} /> Expand</>}
          </button>
        </div>

        {showScenarioTool && (
          <div style={{ marginTop: 14, paddingTop: 12, borderTop: "1px solid #e2e8f0" }}>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 12, alignItems: "flex-end", marginBottom: 12 }}>
              <label style={{ fontSize: "0.82rem", minWidth: 240 }}>
                Reference Scenario
                <select style={{ width: "100%", marginTop: 4 }} value={selectedScenarioKey}
                  onChange={(e) => runScenarioAction(() => api.setScenario(e.target.value as Exclude<ScenarioId, "manual_experiment">))}>
                  {scenarioKeys.map((k) => (
                    <option key={k} value={k}>{scenariosInfo?.[k]?.name ?? k}</option>
                  ))}
                </select>
              </label>

              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                {snapshot?.running ? (
                  <button className="btn" onClick={() => runScenarioAction(() => api.stopSimulation())} disabled={busy}>
                    <Pause size={14} /> Pause
                  </button>
                ) : (
                  <button className="btn btn-primary" onClick={() => runScenarioAction(() => api.startSimulation())} disabled={busy}>
                    <Play size={14} /> Run Sequence
                  </button>
                )}
                <button className="btn" onClick={() => runScenarioAction(() => api.stepSimulation())} disabled={busy}>
                  <StepForward size={14} /> Advance 1 Step
                </button>
                <button className="btn" onClick={() => runScenarioAction(() => api.resetSimulation(false))} disabled={busy}>
                  <RotateCcw size={14} /> Reset
                </button>
              </div>
            </div>

            <div className="grid-2">
              <label style={{ fontSize: "0.8rem" }}>
                Speed ({speedHz.toFixed(1)} Hz):{" "}
                <input type="range" min={0.5} max={4.0} step={0.5} value={speedHz}
                  onChange={(e) => { const v = Number(e.target.value); setSpeedHz(v); api.updateParams({ speed_hz: v }); }} />
              </label>
              <label style={{ fontSize: "0.8rem" }}>
                Noise Scale ({noiseScale.toFixed(2)}×):{" "}
                <input type="range" min={0} max={2.5} step={0.25} value={noiseScale}
                  onChange={(e) => { const v = Number(e.target.value); setNoiseScale(v); api.updateParams({ noise_scale: v }); }} />
              </label>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
