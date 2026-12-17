import React, { useEffect, useState } from "react";
import { FlaskConical } from "lucide-react";
import { api } from "../api/client";
import type { ModuleKey, TelemetrySnapshot } from "../types";
import { Panel3DViewer, type ComponentId } from "../components/Panel3DViewer";
import { PlotlyChart } from "../components/PlotlyChart";
import { StatusBadge } from "../components/StatusBadge";

interface Props {
  snapshot: TelemetrySnapshot | null;
  onRefresh: () => void;
  onNavigate: (m: ModuleKey) => void;
}

const COMPONENT_DETAILS: Record<
  ComponentId,
  { name: string; material: string; dimensions: string; purpose: string }
> = {
  top_face_sheet: {
    name: "Top Face Sheet",
    material: "Aluminium 6061-T6 (2700 kg/m³, Yield 276 MPa, k = 167 W/(m·K))",
    dimensions: "300 × 200 × 1.0 mm",
    purpose: "Carries primary in-plane bending stresses and spreads electronics heat across the panel.",
  },
  honeycomb_core: {
    name: "Honeycomb Core",
    material: "Aluminium 5052-H39 Honeycomb (Hexcel 1/8-5052-0.001, Effective Density 72.1 kg/m³)",
    dimensions: "300 × 200 × 13.0 mm",
    purpose: "Separates the face sheets to boost bending stiffness while minimizing structural mass.",
  },
  bottom_face_sheet: {
    name: "Bottom Face Sheet",
    material: "Aluminium 6061-T6 (2700 kg/m³, Yield 276 MPa, k = 167 W/(m·K))",
    dimensions: "300 × 200 × 1.0 mm",
    purpose: "Completes the symmetric sandwich cross-section and reacts opposite bending stresses.",
  },
};

export const DigitalTwin: React.FC<Props> = ({ snapshot, onRefresh, onNavigate }) => {
  const [readings, setReadings] = useState<any[]>([]);
  const [savedExps, setSavedExps] = useState<any[]>([]);
  const [exploded, setExploded] = useState(false);
  const [showLabels, setShowLabels] = useState(false);
  const [selectedComp, setSelectedComp] = useState<ComponentId | "all">("all");

  useEffect(() => {
    api.getSensorReadings(45).then((res) => setReadings(res.readings));
    api.listExperiments().then((res) => setSavedExps(res.experiments ?? []));
  }, [snapshot?.tick]);

  const activateSavedExperiment = async (expIdStr: string) => {
    const exp = savedExps.find((e) => String(e.id) === expIdStr);
    if (!exp) return;
    await api.applyExperiment({
      experiment_name: exp.name,
      material_id: exp.material_id,
      ambient_temp_c: exp.ambient_temp_c,
      panel_temp_c: exp.panel_temp_c,
      length_mm: exp.length_mm,
      width_mm: exp.width_mm,
      face_thickness_mm: exp.face_thickness_mm,
      core_thickness_mm: exp.core_thickness_mm,
      applied_force_n: exp.applied_force_n,
      applied_area_m2: exp.applied_area_m2,
      vibration_accel_ms2: exp.vibration_accel_ms2,
      vibration_freq_hz: exp.vibration_freq_hz,
      measurement_override: exp.measurement_override,
      measured_temp_c: exp.measured_temp_c,
      measured_vib_ms2: exp.measured_vib_ms2,
      measured_disp_mm: exp.measured_disp_mm,
      run_ml_now: true,
      notes: exp.notes ?? "",
    });
    onRefresh();
  };

  const activeCompInfo = selectedComp !== "all" ? COMPONENT_DETAILS[selectedComp] : null;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Controls Bar */}
      <div className="card" style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
          <button className="btn btn-primary" onClick={() => onNavigate("workbench")}>
            <FlaskConical size={15} /> Engineering Workbench
          </button>
          {savedExps.length > 0 && (
            <select defaultValue="" onChange={(e) => activateSavedExperiment(e.target.value)}>
              <option value="" disabled>Load Saved Experiment...</option>
              {savedExps.map((e) => (
                <option key={e.id} value={e.id}>
                  {e.name} ({e.panel_temp_c} °C, {e.applied_force_n} N)
                </option>
              ))}
            </select>
          )}
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
          <select value={selectedComp} onChange={(e) => setSelectedComp(e.target.value as ComponentId | "all")}>
            <option value="all">All Layers</option>
            <option value="top_face_sheet">Top Face Sheet</option>
            <option value="honeycomb_core">Honeycomb Core</option>
            <option value="bottom_face_sheet">Bottom Face Sheet</option>
          </select>
          <button className="btn" onClick={() => setShowLabels((v) => !v)}>
            {showLabels ? "Labels On" : "Labels Off"}
          </button>
          <button className="btn" onClick={() => setExploded((v) => !v)}>
            {exploded ? "Assembled View" : "Exploded View"}
          </button>
        </div>
      </div>

      <div className="grid-2">
        {/* Interactive 3D Twin */}
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
            <h2 className="card-title" style={{ margin: 0 }}>
              3D Panel Twin — {snapshot?.experiment_name ?? "Reference"}
            </h2>
            <div style={{ display: "flex", gap: 6 }}>
              <StatusBadge status={snapshot?.health_status ?? "Healthy"} />
              <StatusBadge status={`ML: ${snapshot?.ml_label ?? "Normal"}`} />
            </div>
          </div>

          <Panel3DViewer
            snapshot={snapshot}
            twinMode
            exploded={exploded}
            explodeDistanceMm={28}
            showLabels={showLabels}
            selectedComponent={selectedComp}
            onSelectComponent={(c) => setSelectedComp(c)}
            height={390}
          />

          {activeCompInfo && (
            <div style={{ marginTop: 10, background: "#eff6ff", border: "1px solid #bfdbfe", borderRadius: 8, padding: "9px 12px", fontSize: "0.83rem" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong>{activeCompInfo.name}</strong>
                <button className="btn" style={{ padding: "2px 8px", fontSize: "0.75rem" }} onClick={() => setSelectedComp("all")}>
                  Reset
                </button>
              </div>
              <div>{activeCompInfo.material} • {activeCompInfo.dimensions}</div>
              <div style={{ color: "#334155", marginTop: 2 }}>{activeCompInfo.purpose}</div>
            </div>
          )}
        </div>

        {/* Telemetry & Trend */}
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card">
            <h2 className="card-title">Active Engineering State</h2>
            {snapshot ? (
              <div className="grid-3">
                <div>
                  <div className="kpi-label">Temperature</div>
                  <div className="kpi-value">{snapshot.temperature_c.toFixed(2)} °C</div>
                </div>
                <div>
                  <div className="kpi-label">Vibration RMS</div>
                  <div className="kpi-value">{snapshot.vibration_rms_ms2.toFixed(3)} m/s²</div>
                </div>
                <div>
                  <div className="kpi-label">Displacement</div>
                  <div className="kpi-value">{snapshot.displacement_mm.toFixed(4)} mm</div>
                </div>
                <div>
                  <div className="kpi-label">Thermal ΔL</div>
                  <div className="kpi-value" style={{ fontSize: "1.2rem" }}>
                    {snapshot.thermal_expansion_mm.toFixed(4)} mm
                  </div>
                </div>
                <div>
                  <div className="kpi-label">Thermal Strain</div>
                  <div className="kpi-value" style={{ fontSize: "1.2rem" }}>
                    {snapshot.strain_ue.toFixed(1)} µε
                  </div>
                </div>
                <div>
                  <div className="kpi-label">Nominal Stress</div>
                  <div className="kpi-value" style={{ fontSize: "1.2rem" }}>
                    {snapshot.nominal_stress_mpa.toFixed(2)} MPa
                  </div>
                </div>
              </div>
            ) : (
              <p>Loading state...</p>
            )}
          </div>

          <div className="card">
            <h2 className="card-title">Measurement Trend</h2>
            {readings.length < 2 ? (
              <p style={{ color: "#64748b", fontSize: "0.86rem", margin: 0 }}>
                At least 2 recorded measurements are required to display a trend. Apply another investigation or
                measurement update in the <strong>Engineering Workbench</strong>.
              </p>
            ) : (
              <PlotlyChart
                height={260}
                data={[
                  {
                    type: "scatter",
                    mode: "lines+markers",
                    name: "Temp (°C)",
                    x: readings.map((r) => r.id),
                    y: readings.map((r) => r.temperature_c),
                    line: { color: "#ef4444" },
                  },
                  {
                    type: "scatter",
                    mode: "lines+markers",
                    name: "Vibration RMS (m/s²)",
                    x: readings.map((r) => r.id),
                    y: readings.map((r) => r.vibration_rms_ms2),
                    yaxis: "y2",
                    line: { color: "#2563eb" },
                  },
                ]}
                layout={{
                  xaxis: { title: { text: "Record Index" } },
                  yaxis: { title: { text: "Temp (°C)" } },
                  yaxis2: {
                    title: { text: "Vibration (m/s²)" },
                    overlaying: "y",
                    side: "right",
                  },
                  legend: { orientation: "h", y: 1.15 },
                }}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
