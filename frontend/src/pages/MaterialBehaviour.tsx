import React, { useEffect, useState } from "react";
import { ChevronDown, ChevronUp } from "lucide-react";
import { api } from "../api/client";
import type { TelemetrySnapshot } from "../types";
import { PlotlyChart } from "../components/PlotlyChart";

interface Props {
  snapshot: TelemetrySnapshot | null;
}

export const MaterialBehaviour: React.FC<Props> = ({ snapshot }) => {
  const [customInputs, setCustomInputs] = useState({
    temperature_c: 80,
    reference_temp_c: 20,
    length_mm: 300,
    width_mm: 200,
    face_thickness_mm: 1.0,
    core_thickness_mm: 13.0,
    applied_force_n: 500,
    vibration_amplitude_ms2: 5.0,
    vibration_freq_hz: 45,
    material_id: "al_6061_t6",
  });
  const [calc, setCalc] = useState<any>(null);
  const [showDetails, setShowDetails] = useState(false);

  useEffect(() => {
    if (snapshot) {
      const mc = snapshot.manual_config;
      const synced = {
        temperature_c: snapshot.temperature_c,
        reference_temp_c: mc?.ambient_temp_c ?? 20,
        length_mm: mc?.length_mm ?? 300,
        width_mm: mc?.width_mm ?? 200,
        face_thickness_mm: mc?.face_thickness_mm ?? 1.0,
        core_thickness_mm: mc?.core_thickness_mm ?? 13.0,
        applied_force_n: snapshot.applied_force_n ?? mc?.applied_force_n ?? 500,
        vibration_amplitude_ms2: snapshot.vibration_rms_ms2,
        vibration_freq_hz: mc?.vibration_freq_hz ?? 45,
        material_id: mc?.material_id ?? "al_6061_t6",
      };
      setCustomInputs(synced);
      api.evaluateCalculations(synced).then(setCalc);
    } else {
      api.evaluateCalculations(customInputs).then(setCalc);
    }
  }, []);

  const syncFromLive = () => {
    if (!snapshot) return;
    const mc = snapshot.manual_config;
    const next = {
      temperature_c: snapshot.temperature_c,
      reference_temp_c: mc?.ambient_temp_c ?? 20,
      length_mm: mc?.length_mm ?? 300,
      width_mm: mc?.width_mm ?? 200,
      face_thickness_mm: mc?.face_thickness_mm ?? 1.0,
      core_thickness_mm: mc?.core_thickness_mm ?? 13.0,
      applied_force_n: snapshot.applied_force_n ?? mc?.applied_force_n ?? 500,
      vibration_amplitude_ms2: snapshot.vibration_rms_ms2,
      vibration_freq_hz: mc?.vibration_freq_hz ?? 45,
      material_id: mc?.material_id ?? "al_6061_t6",
    };
    setCustomInputs(next);
    api.evaluateCalculations(next).then(setCalc);
  };

  const runCalculator = (e: React.FormEvent) => {
    e.preventDefault();
    api.evaluateCalculations(customInputs).then(setCalc);
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Parameter Form */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 10 }}>
          <h2 className="card-title" style={{ margin: 0 }}>Panel Parameters &amp; Load Inputs</h2>
          {snapshot && (
            <button type="button" className="btn" onClick={syncFromLive}>
              Sync Active Investigation ({snapshot.experiment_name})
            </button>
          )}
        </div>

        <form onSubmit={runCalculator} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div className="grid-4">
            <label style={{ fontSize: "0.8rem" }}>
              Face Sheet Material
              <select style={{ width: "100%", marginTop: 3 }} value={customInputs.material_id}
                onChange={(e) => setCustomInputs({ ...customInputs, material_id: e.target.value })}>
                <option value="al_6061_t6">Aluminium 6061-T6 (Selected)</option>
                <option value="al_5052_h32">Aluminium 5052-H32 (Alternative)</option>
              </select>
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Panel Temp (°C)
              <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={customInputs.temperature_c}
                onChange={(e) => setCustomInputs({ ...customInputs, temperature_c: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Reference Temp (°C)
              <input type="number" step="1" style={{ width: "100%", marginTop: 3 }} value={customInputs.reference_temp_c}
                onChange={(e) => setCustomInputs({ ...customInputs, reference_temp_c: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Axial Force (N)
              <input type="number" step="50" min={0} style={{ width: "100%", marginTop: 3 }} value={customInputs.applied_force_n}
                onChange={(e) => setCustomInputs({ ...customInputs, applied_force_n: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Vibration Accel (m/s²)
              <input type="number" step="0.5" min={0} style={{ width: "100%", marginTop: 3 }} value={customInputs.vibration_amplitude_ms2}
                onChange={(e) => setCustomInputs({ ...customInputs, vibration_amplitude_ms2: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Length L (mm)
              <input type="number" min={20} style={{ width: "100%", marginTop: 3 }} value={customInputs.length_mm}
                onChange={(e) => setCustomInputs({ ...customInputs, length_mm: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Width W (mm)
              <input type="number" min={20} style={{ width: "100%", marginTop: 3 }} value={customInputs.width_mm}
                onChange={(e) => setCustomInputs({ ...customInputs, width_mm: Number(e.target.value) })} />
            </label>
            <label style={{ fontSize: "0.8rem" }}>
              Skin / Core Thickness (mm)
              <div style={{ display: "flex", gap: 6, marginTop: 3 }}>
                <input type="number" step="0.2" min={0.2} style={{ width: "50%" }} value={customInputs.face_thickness_mm}
                  onChange={(e) => setCustomInputs({ ...customInputs, face_thickness_mm: Number(e.target.value) })} />
                <input type="number" step="1" min={2} style={{ width: "50%" }} value={customInputs.core_thickness_mm}
                  onChange={(e) => setCustomInputs({ ...customInputs, core_thickness_mm: Number(e.target.value) })} />
              </div>
            </label>
          </div>
          <div>
            <button type="submit" className="btn btn-primary">Calculate Material Behaviour</button>
          </div>
        </form>
      </div>

      {/* Calculated Engineering Results Summary */}
      {calc && (
        <>
          <div className="card">
            <h2 className="card-title">Calculated Material Behaviour ({calc.material_name})</h2>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Quantity</th>
                  <th>Calculated Output</th>
                  <th>Units</th>
                  <th>Key Inputs &amp; Engineering Assumption</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Thermal Expansion (ΔL)</strong></td>
                  <td><strong>{calc.formulas.thermal_expansion.output_mm}</strong></td>
                  <td>mm</td>
                  <td style={{ fontSize: "0.81rem" }}>
                    ΔT = {calc.inputs.delta_t_c} °C, L = {calc.inputs.length_mm} mm, α = {calc.inputs.alpha_per_c} /°C. {calc.formulas.thermal_expansion.assumption}
                  </td>
                </tr>
                <tr>
                  <td><strong>Sandwich Panel Mass</strong></td>
                  <td><strong>{calc.formulas.mass.total_sandwich_mass_kg}</strong></td>
                  <td>kg</td>
                  <td style={{ fontSize: "0.81rem" }}>
                    Skins: {calc.formulas.mass.face_sheets_mass_kg} kg + Core: {calc.formulas.mass.honeycomb_core_mass_kg} kg ({calc.formulas.mass.mass_savings_percent}% lighter than solid plate). {calc.formulas.mass.assumption}
                  </td>
                </tr>
                <tr>
                  <td><strong>Nominal Face-Sheet Stress (σ)</strong></td>
                  <td><strong>{calc.formulas.stress.output_mpa}</strong></td>
                  <td>MPa</td>
                  <td style={{ fontSize: "0.81rem" }}>
                    F = {calc.inputs.applied_force_n} N across {calc.inputs.face_cross_section_area_m2} m² (Yield SF: {calc.formulas.stress.nominal_safety_factor ?? "—"}×). {calc.formulas.stress.assumption}
                  </td>
                </tr>
                <tr>
                  <td><strong>Total Axial Strain (ε)</strong></td>
                  <td><strong>{calc.formulas.strain.total_strain_ue}</strong></td>
                  <td>µε</td>
                  <td style={{ fontSize: "0.81rem" }}>
                    Thermal: {calc.formulas.strain.thermal_strain_ue} µε + Mechanical: {calc.formulas.strain.mechanical_strain_ue} µε. {calc.formulas.strain.assumption}
                  </td>
                </tr>
                <tr>
                  <td><strong>Vibration RMS</strong></td>
                  <td><strong>{calc.formulas.vibration_rms.output_ms2}</strong></td>
                  <td>m/s²</td>
                  <td style={{ fontSize: "0.81rem" }}>
                    {calc.formulas.vibration_rms.sample_count} acceleration samples at {calc.formulas.vibration_rms.dominant_freq_hz} Hz. {calc.formulas.vibration_rms.assumption}
                  </td>
                </tr>
              </tbody>
            </table>

            {calc.assumption_notes?.length > 0 && (
              <div style={{ marginTop: 10, fontSize: "0.8rem", color: "#92400e", background: "#fffbeb", padding: "8px 10px", borderRadius: 6 }}>
                {calc.assumption_notes.map((n: string, i: number) => <div key={i}>• {n}</div>)}
              </div>
            )}
          </div>

          {/* Compact Expandable Calculation Details */}
          <div className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", cursor: "pointer" }}
              onClick={() => setShowDetails((v) => !v)}>
              <h2 className="card-title" style={{ margin: 0 }}>Calculation Details (Equations, Substitutions &amp; Waveform)</h2>
              <button type="button" className="btn">
                {showDetails ? <><ChevronUp size={15} /> Hide</> : <><ChevronDown size={15} /> Show Details</>}
              </button>
            </div>

            {showDetails && (
              <div style={{ marginTop: 14, display: "flex", flexDirection: "column", gap: 12 }}>
                <div className="grid-2" style={{ fontSize: "0.82rem" }}>
                  <div className="formula-box">
                    <strong>Thermal Expansion:</strong> {calc.formulas.thermal_expansion.equation}<br />
                    = {calc.inputs.alpha_per_c} × {calc.inputs.length_mm} mm × {calc.inputs.delta_t_c} °C = {calc.formulas.thermal_expansion.output_mm} mm
                  </div>
                  <div className="formula-box">
                    <strong>Nominal Stress:</strong> {calc.formulas.stress.equation}<br />
                    = {calc.inputs.applied_force_n} N / {calc.inputs.face_cross_section_area_m2} m² = {calc.formulas.stress.output_mpa} MPa
                  </div>
                  <div className="formula-box">
                    <strong>Strain:</strong> {calc.formulas.strain.equation}<br />
                    = {calc.formulas.strain.thermal_strain_ue} µε (thermal) + {calc.formulas.strain.mechanical_strain_ue} µε (mech)
                  </div>
                  <div className="formula-box">
                    <strong>Mass &amp; RMS:</strong> {calc.formulas.mass.equation} | {calc.formulas.vibration_rms.equation}<br />
                    Mass = {calc.formulas.mass.total_sandwich_mass_kg} kg | RMS = {calc.formulas.vibration_rms.output_ms2} m/s²
                  </div>
                </div>

                {calc.formulas.vibration_rms.waveform_preview_ms2?.length > 0 && (
                  <PlotlyChart
                    height={165}
                    data={[
                      {
                        type: "scatter",
                        mode: "lines",
                        name: "x(t) m/s²",
                        y: calc.formulas.vibration_rms.waveform_preview_ms2,
                        line: { color: "#2563eb", width: 1.8 },
                      },
                    ]}
                    layout={{
                      margin: { t: 16, r: 12, b: 32, l: 44 },
                      xaxis: { title: { text: "Sample Index" } },
                      yaxis: { title: { text: "Accel (m/s²)" } },
                    }}
                  />
                )}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};
