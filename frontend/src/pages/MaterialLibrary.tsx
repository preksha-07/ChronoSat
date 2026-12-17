import React, { useEffect, useState } from "react";
import { api } from "../api/client";
import type { MaterialItem } from "../types";
import { PlotlyChart } from "../components/PlotlyChart";
import { StatusBadge } from "../components/StatusBadge";

const PROPERTY_TOOLTIPS: Record<string, string> = {
  density_kg_m3: "Mass per unit volume (governs total panel mass)",
  youngs_modulus_gpa: "Elastic stiffness under axial/bending stress",
  poissons_ratio: "Lateral contraction per unit axial strain",
  yield_strength_mpa: "Stress limit before permanent plastic deformation",
  cte_um_m_c: "Fractional length change per °C (ΔL = α·L·ΔT)",
  thermal_conductivity_w_mk: "Heat conduction rate across the skin",
  compressive_modulus_mpa: "Out-of-plane flatwise core stiffness",
  compressive_strength_mpa: "Stabilized flatwise core crush strength",
  shear_modulus_l_mpa: "Plate shear stiffness along ribbon (L) direction",
  shear_modulus_w_mpa: "Plate shear stiffness along transverse (W) direction",
};

export const MaterialLibrary: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [compareA, setCompareA] = useState("al_6061_t6");
  const [compareB, setCompareB] = useState("al_5052_h32");
  const [impactTempC, setImpactTempC] = useState(80);
  const [geom, setGeom] = useState({
    length_mm: 300,
    width_mm: 200,
    face_thickness_mm: 1.0,
    core_thickness_mm: 13.0,
  });
  const [impact6061, setImpact6061] = useState<any>(null);
  const [impact5052, setImpact5052] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getMaterials().then(setData).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    const base = {
      temperature_c: impactTempC,
      reference_temp_c: 20,
      length_mm: geom.length_mm,
      width_mm: geom.width_mm,
      face_thickness_mm: geom.face_thickness_mm,
      core_thickness_mm: geom.core_thickness_mm,
      applied_force_n: 500,
      vibration_amplitude_ms2: 2.0,
    };
    api.evaluateCalculations({ ...base, material_id: "al_6061_t6" }).then(setImpact6061);
    api.evaluateCalculations({ ...base, material_id: "al_5052_h32" }).then(setImpact5052);
  }, [impactTempC, geom]);

  if (error) return <div className="warning-banner">{error}</div>;
  if (!data) return <div className="card">Loading Material Library...</div>;

  const materials: MaterialItem[] = data.materials;
  const matA = materials.find((m) => m.id === compareA) ?? materials[0];
  const matB = materials.find((m) => m.id === compareB) ?? materials[1];
  const solidAlloys = materials.filter((m) => m.id !== "honeycomb_5052_core");

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Material Cards with concise justification, advantages, limitations, and sources */}
      <div className="grid-3">
        {materials.map((m) => (
          <div key={m.id} className="card" style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 8 }}>
              <div>
                <h3 style={{ margin: "0 0 2px", fontSize: "0.98rem" }}>{m.name}</h3>
                <div style={{ fontSize: "0.78rem", color: "#2563eb", fontWeight: 600 }}>{m.used_in}</div>
              </div>
              <StatusBadge status={m.selected ? "Selected" : "Alternative"} />
            </div>

            <div style={{ fontSize: "0.8rem", color: "#334155" }}>
              <strong>Pros:</strong> {m.advantages.slice(0, 2).join(" ")}
            </div>
            <div style={{ fontSize: "0.8rem", color: "#475569" }}>
              <strong>Limits:</strong> {m.limitations.slice(0, 2).join(" ")}
            </div>

            <div style={{ background: "#f8fafc", padding: "7px 9px", borderRadius: 6, fontSize: "0.79rem", color: "#0f172a" }}>
              <strong>Selection:</strong> {m.selection_decision}
            </div>

            <div style={{ fontSize: "0.75rem", color: "#475569", marginTop: "auto" }}>
              <strong>Source:</strong>{" "}
              <a href={m.source_url} target="_blank" rel="noreferrer" style={{ color: "#2563eb" }}>
                {m.source}
              </a>
            </div>
          </div>
        ))}
      </div>

      {/* Side-by-Side Comparison + Compact Trade-Off Explorer */}
      <div className="grid-2">
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 10 }}>
            <h2 className="card-title" style={{ margin: 0 }}>Side-by-Side Property Comparison</h2>
            <div style={{ display: "flex", gap: 8 }}>
              <select value={compareA} onChange={(e) => setCompareA(e.target.value)}>
                {materials.map((m) => (
                  <option key={m.id} value={m.id}>{m.name}</option>
                ))}
              </select>
              <select value={compareB} onChange={(e) => setCompareB(e.target.value)}>
                {materials.map((m) => (
                  <option key={m.id} value={m.id}>{m.name}</option>
                ))}
              </select>
            </div>
          </div>

          <table className="data-table">
            <thead>
              <tr>
                <th>Property</th>
                <th>{matA.name}</th>
                <th>{matB.name}</th>
              </tr>
            </thead>
            <tbody>
              {Array.from(
                new Set([...Object.keys(matA.properties), ...Object.keys(matB.properties)])
              ).map((propKey) => {
                const a = matA.properties[propKey];
                const b = matB.properties[propKey];
                return (
                  <tr key={propKey} title={PROPERTY_TOOLTIPS[propKey] ?? ""}>
                    <td>
                      <div style={{ fontWeight: 600 }}>{propKey.replace(/_/g, " ")}</div>
                      {PROPERTY_TOOLTIPS[propKey] && (
                        <div style={{ fontSize: "0.72rem", color: "#64748b" }}>{PROPERTY_TOOLTIPS[propKey]}</div>
                      )}
                    </td>
                    <td>
                      {a ? (
                        <>
                          <strong>{a.value !== null ? `${a.value} ${a.unit}` : "N/A"}</strong>
                          <div style={{ fontSize: "0.73rem", color: a.verified ? "#64748b" : "#b45309" }}>
                            {a.note}
                          </div>
                        </>
                      ) : "—"}
                    </td>
                    <td>
                      {b ? (
                        <>
                          <strong>{b.value !== null ? `${b.value} ${b.unit}` : "N/A"}</strong>
                          <div style={{ fontSize: "0.73rem", color: b.verified ? "#64748b" : "#b45309" }}>
                            {b.note}
                          </div>
                        </>
                      ) : "—"}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card">
            <h2 className="card-title">Face-Sheet Trade-Off &amp; Geometry Explorer</h2>
            <div className="grid-3" style={{ gap: 8, marginBottom: 10 }}>
              <label style={{ fontSize: "0.78rem" }}>
                Length (mm)
                <input type="number" min={50} max={1000} value={geom.length_mm}
                  onChange={(e) => setGeom({ ...geom, length_mm: Number(e.target.value) })} style={{ width: "100%", marginTop: 2 }} />
              </label>
              <label style={{ fontSize: "0.78rem" }}>
                Width (mm)
                <input type="number" min={50} max={1000} value={geom.width_mm}
                  onChange={(e) => setGeom({ ...geom, width_mm: Number(e.target.value) })} style={{ width: "100%", marginTop: 2 }} />
              </label>
              <label style={{ fontSize: "0.78rem" }}>
                Temp (°C, ref 20)
                <input type="number" step="5" value={impactTempC}
                  onChange={(e) => setImpactTempC(Number(e.target.value))} style={{ width: "100%", marginTop: 2 }} />
              </label>
              <label style={{ fontSize: "0.78rem" }}>
                Skin Thick. (mm)
                <input type="number" step="0.2" min={0.4} max={5} value={geom.face_thickness_mm}
                  onChange={(e) => setGeom({ ...geom, face_thickness_mm: Number(e.target.value) })} style={{ width: "100%", marginTop: 2 }} />
              </label>
              <label style={{ fontSize: "0.78rem" }}>
                Core Height (mm)
                <input type="number" step="1" min={3} max={40} value={geom.core_thickness_mm}
                  onChange={(e) => setGeom({ ...geom, core_thickness_mm: Number(e.target.value) })} style={{ width: "100%", marginTop: 2 }} />
              </label>
            </div>

            {impact6061 && impact5052 && (
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Metric</th>
                    <th>Al 6061-T6 Skins</th>
                    <th>Al 5052-H32 Skins</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>Sandwich Mass</td>
                    <td><strong>{impact6061.formulas.mass.total_sandwich_mass_kg} kg</strong> ({impact6061.formulas.mass.mass_savings_percent}% saved)</td>
                    <td><strong>{impact5052.formulas.mass.total_sandwich_mass_kg} kg</strong> ({impact5052.formulas.mass.mass_savings_percent}% saved)</td>
                  </tr>
                  <tr>
                    <td>Thermal Expansion ΔL</td>
                    <td>{impact6061.formulas.thermal_expansion.output_mm} mm</td>
                    <td>{impact5052.formulas.thermal_expansion.output_mm} mm</td>
                  </tr>
                  <tr>
                    <td>Yield Strength / Conductivity</td>
                    <td><strong>276 MPa / 167 W/(m·K)</strong></td>
                    <td>193 MPa / 138 W/(m·K)</td>
                  </tr>
                </tbody>
              </table>
            )}
          </div>

          <div className="card">
            <h2 className="card-title">Face-Sheet Property Comparison</h2>
            <PlotlyChart
              height={235}
              data={[
                {
                  type: "bar",
                  name: "Al 6061-T6 (Selected)",
                  x: ["Yield Strength (MPa)", "Thermal Cond. (W/m·K)", "Young's Mod. (GPa)"],
                  y: [
                    solidAlloys[0].properties.yield_strength_mpa.value,
                    solidAlloys[0].properties.thermal_conductivity_w_mk.value,
                    solidAlloys[0].properties.youngs_modulus_gpa.value,
                  ],
                  marker: { color: "#2563eb" },
                },
                {
                  type: "bar",
                  name: "Al 5052-H32 (Alternative)",
                  x: ["Yield Strength (MPa)", "Thermal Cond. (W/m·K)", "Young's Mod. (GPa)"],
                  y: [
                    solidAlloys[1].properties.yield_strength_mpa.value,
                    solidAlloys[1].properties.thermal_conductivity_w_mk.value,
                    solidAlloys[1].properties.youngs_modulus_gpa.value,
                  ],
                  marker: { color: "#64748b" },
                },
              ]}
              layout={{ barmode: "group", margin: { t: 16, r: 16, b: 36, l: 46 } }}
            />
          </div>
        </div>
      </div>
    </div>
  );
};
