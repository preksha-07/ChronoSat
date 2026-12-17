import React, { useState } from "react";
import { Layers, Eye, Tag } from "lucide-react";
import { Panel3DViewer, type ComponentId } from "../components/Panel3DViewer";

const COMPONENT_INFO: Record<
  ComponentId,
  { title: string; material: string; dimensions: string; role: string }
> = {
  top_face_sheet: {
    title: "Top Face Sheet",
    material: "Aluminium 6061-T6 (2700 kg/m³, Yield 276 MPa, k = 167 W/(m·K))",
    dimensions: "300.0 mm × 200.0 mm × 1.0 mm (Z: +6.5 to +7.5 mm)",
    role: "Carries primary in-plane bending stresses and spreads electronics heat across the panel.",
  },
  honeycomb_core: {
    title: "Honeycomb Core",
    material: "Aluminium 5052-H39 Honeycomb (Hexcel 1/8-5052-0.001, Effective Density 72.1 kg/m³)",
    dimensions: "300.0 mm × 200.0 mm × 13.0 mm (Z: -6.5 to +6.5 mm)",
    role: "Separates the face sheets to increase bending stiffness while resisting transverse shear and compression.",
  },
  bottom_face_sheet: {
    title: "Bottom Face Sheet",
    material: "Aluminium 6061-T6 (2700 kg/m³, Yield 276 MPa, k = 167 W/(m·K))",
    dimensions: "300.0 mm × 200.0 mm × 1.0 mm (Z: -7.5 to -6.5 mm)",
    role: "Completes the symmetric sandwich cross-section and reacts opposite bending stress.",
  },
};

export const CadModelViewer: React.FC = () => {
  const [exploded, setExploded] = useState(true);
  const [explodeDist, setExplodeDist] = useState(32);
  const [showLabels, setShowLabels] = useState(true);
  const [selected, setSelected] = useState<ComponentId | "all">("all");

  const activeInfo = selected !== "all" ? COMPONENT_INFO[selected] : null;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Controls */}
      <div className="card" style={{ display: "flex", flexWrap: "wrap", gap: 12, alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
          <button
            className={`btn ${!exploded ? "btn-primary" : ""}`}
            onClick={() => setExploded(false)}
          >
            <Layers size={15} /> Assembled View
          </button>
          <button
            className={`btn ${exploded ? "btn-primary" : ""}`}
            onClick={() => setExploded(true)}
          >
            <Eye size={15} /> Exploded View
          </button>
          <button
            className={`btn ${showLabels ? "btn-primary" : ""}`}
            onClick={() => setShowLabels((v) => !v)}
          >
            <Tag size={15} /> {showLabels ? "Labels On" : "Labels Off"}
          </button>
        </div>

        <div style={{ display: "flex", gap: 14, alignItems: "center", flexWrap: "wrap" }}>
          {exploded && (
            <label style={{ fontSize: "0.84rem", display: "flex", alignItems: "center", gap: 8 }}>
              Separation ({explodeDist} mm):
              <input
                type="range"
                min={14}
                max={54}
                value={explodeDist}
                onChange={(e) => setExplodeDist(Number(e.target.value))}
              />
            </label>
          )}
          <label style={{ fontSize: "0.84rem" }}>
            Component:{" "}
            <select
              value={selected}
              onChange={(e) => setSelected(e.target.value as ComponentId | "all")}
            >
              <option value="all">All Components</option>
              <option value="top_face_sheet">Top Face Sheet (Al 6061-T6)</option>
              <option value="honeycomb_core">Honeycomb Core (Al 5052)</option>
              <option value="bottom_face_sheet">Bottom Face Sheet (Al 6061-T6)</option>
            </select>
          </label>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2 className="card-title">3D Sandwich Panel Assembly</h2>
          <Panel3DViewer
            exploded={exploded}
            explodeDistanceMm={explodeDist}
            showLabels={showLabels}
            selectedComponent={selected}
            onSelectComponent={(c) => setSelected(c)}
            height={440}
          />
        </div>

        <div className="card" style={{ alignSelf: "start" }}>
          <h2 className="card-title">
            {activeInfo ? activeInfo.title : "Panel Dimensions & Construction"}
          </h2>
          {activeInfo ? (
            <div style={{ fontSize: "0.88rem", display: "flex", flexDirection: "column", gap: 10 }}>
              <div><strong>Material:</strong> {activeInfo.material}</div>
              <div><strong>Dimensions:</strong> {activeInfo.dimensions}</div>
              <div><strong>Structural Role:</strong> {activeInfo.role}</div>
              <button className="btn" style={{ alignSelf: "flex-start" }} onClick={() => setSelected("all")}>
                Show All Components
              </button>
            </div>
          ) : (
            <table className="data-table">
              <tbody>
                <tr><th>Overall Envelope</th><td>300.0 mm (L) × 200.0 mm (W) × 15.0 mm (H)</td></tr>
                <tr><th>Top Face Sheet</th><td>300 × 200 × 1.0 mm — Aluminium 6061-T6</td></tr>
                <tr><th>Honeycomb Core</th><td>300 × 200 × 13.0 mm — Aluminium 5052-H39</td></tr>
                <tr><th>Bottom Face Sheet</th><td>300 × 200 × 1.0 mm — Aluminium 6061-T6</td></tr>
                <tr><th>Total Sandwich Mass</th><td>0.3802 kg (84.4% lighter than solid 15 mm plate)</td></tr>
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
};
