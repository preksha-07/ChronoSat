import React, { Suspense, useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame, useLoader } from "@react-three/fiber";
import { Html, OrbitControls } from "@react-three/drei";
import * as THREE from "three";
import { STLLoader } from "three/examples/jsm/loaders/STLLoader.js";
import type { TelemetrySnapshot } from "../types";

export type ComponentId = "top_face_sheet" | "honeycomb_core" | "bottom_face_sheet";

interface Panel3DViewerProps {
  snapshot?: TelemetrySnapshot | null;
  exploded?: boolean;
  explodeDistanceMm?: number;
  showLabels?: boolean;
  selectedComponent?: ComponentId | "all";
  onSelectComponent?: (c: ComponentId) => void;
  height?: number;
  twinMode?: boolean;
}

const MM_TO_SCENE = 0.02; // 300 mm -> 6.0 scene units

function tempToColor(tempC: number | undefined, baseHex: string): THREE.Color {
  if (tempC === undefined) return new THREE.Color(baseHex);
  if (tempC < 10) {
    const cold = Math.min(1, (10 - tempC) / 50);
    return new THREE.Color(baseHex).lerp(new THREE.Color("#38bdf8"), 0.25 + cold * 0.55);
  }
  const t = Math.max(0, Math.min(1, (tempC - 20) / 85));
  if (t < 0.4) {
    return new THREE.Color(baseHex).lerp(new THREE.Color("#60a5fa"), 0.12);
  }
  if (t < 0.72) {
    return new THREE.Color(baseHex).lerp(new THREE.Color("#f59e0b"), (t - 0.4) * 1.6);
  }
  return new THREE.Color(baseHex).lerp(new THREE.Color("#ef4444"), Math.min(0.85, 0.4 + (t - 0.72) * 1.6));
}

const PanelMeshes: React.FC<{
  snapshot?: TelemetrySnapshot | null;
  exploded: boolean;
  explodeDistanceMm: number;
  showLabels: boolean;
  selectedComponent: ComponentId | "all";
  onSelectComponent?: (c: ComponentId) => void;
  twinMode: boolean;
}> = ({
  snapshot,
  exploded,
  explodeDistanceMm,
  showLabels,
  selectedComponent,
  onSelectComponent,
  twinMode,
}) => {
  const [topGeom, coreGeom, bottomGeom] = useLoader(STLLoader, [
    "/models/top_face_sheet.stl",
    "/models/honeycomb_core.stl",
    "/models/bottom_face_sheet.stl",
  ]);

  useEffect(() => {
    topGeom.computeVertexNormals();
    coreGeom.computeVertexNormals();
    bottomGeom.computeVertexNormals();
  }, [topGeom, coreGeom, bottomGeom]);

  const groupRef = useRef<THREE.Group>(null);
  const pulseRef = useRef<THREE.Mesh>(null);

  const explodeMm = exploded ? explodeDistanceMm : 0;
  const tempC = twinMode ? snapshot?.temperature_c : undefined;

  // Distinct brushed aluminium skins vs warm anodized-gold honeycomb core for clear layer contrast
  const topColor = useMemo(() => tempToColor(tempC, "#cbd5e1"), [tempC]);
  const coreColor = useMemo(() => tempToColor(tempC, "#d4a64a"), [tempC]);
  const bottomColor = useMemo(() => tempToColor(tempC, "#cbd5e1"), [tempC]);

  useFrame((state) => {
    const g = groupRef.current;
    if (!g) return;
    if (twinMode && snapshot) {
      const t = state.clock.getElapsedTime();
      const vibAmp = Math.min(0.08, snapshot.vibration_rms_ms2 * 0.0065);
      const freq = snapshot.vibration_rms_ms2 >= 4.5 ? 24 : 10;
      g.position.y = Math.sin(t * freq) * vibAmp;

      const thermalStretch = 1.0 + Math.max(-0.02, Math.min(0.06, snapshot.thermal_expansion_mm * 0.08));
      g.scale.set(
        MM_TO_SCENE * thermalStretch,
        MM_TO_SCENE * thermalStretch,
        MM_TO_SCENE
      );
    } else {
      g.position.y = 0;
      g.scale.set(MM_TO_SCENE, MM_TO_SCENE, MM_TO_SCENE);
    }

    if (pulseRef.current) {
      const s = 1.0 + 0.14 * Math.sin(state.clock.getElapsedTime() * 5.0);
      pulseRef.current.scale.set(s, s, 1);
    }
  });

  const opacityFor = (id: ComponentId) =>
    selectedComponent === "all" || selectedComponent === id ? 1.0 : 0.22;

  const isHighlighted = (id: ComponentId) => selectedComponent === id;

  return (
    <group rotation={[-Math.PI / 2, 0, 0]} ref={groupRef} scale={[MM_TO_SCENE, MM_TO_SCENE, MM_TO_SCENE]}>
      {/* Bottom Face Sheet (Al 6061-T6) */}
      <mesh
        geometry={bottomGeom}
        position={[0, 0, -explodeMm]}
        onClick={(e) => {
          e.stopPropagation();
          onSelectComponent?.("bottom_face_sheet");
        }}
      >
        <meshStandardMaterial
          color={isHighlighted("bottom_face_sheet") ? "#3b82f6" : bottomColor}
          metalness={0.62}
          roughness={0.32}
          transparent={opacityFor("bottom_face_sheet") < 1}
          opacity={opacityFor("bottom_face_sheet")}
        />
        {showLabels && (
          <Html position={[0, -118, -9 - explodeMm]} center distanceFactor={11}>
            <div className="stl-label">Bottom Face Sheet (Al 6061-T6, 1 mm)</div>
          </Html>
        )}
      </mesh>

      {/* Honeycomb Core (Al 5052) */}
      <mesh
        geometry={coreGeom}
        onClick={(e) => {
          e.stopPropagation();
          onSelectComponent?.("honeycomb_core");
        }}
      >
        <meshStandardMaterial
          color={isHighlighted("honeycomb_core") ? "#2563eb" : coreColor}
          metalness={0.5}
          roughness={0.38}
          transparent={opacityFor("honeycomb_core") < 1}
          opacity={opacityFor("honeycomb_core")}
        />
        {showLabels && (
          <Html position={[-172, 0, 0]} center distanceFactor={11}>
            <div className="stl-label">Honeycomb Core (Al 5052, 13 mm)</div>
          </Html>
        )}
      </mesh>

      {/* Top Face Sheet (Al 6061-T6) */}
      <mesh
        geometry={topGeom}
        position={[0, 0, explodeMm]}
        onClick={(e) => {
          e.stopPropagation();
          onSelectComponent?.("top_face_sheet");
        }}
      >
        <meshStandardMaterial
          color={isHighlighted("top_face_sheet") ? "#3b82f6" : topColor}
          metalness={0.65}
          roughness={0.28}
          transparent={opacityFor("top_face_sheet") < 1}
          opacity={opacityFor("top_face_sheet")}
        />
        {showLabels && (
          <Html position={[0, 118, 9 + explodeMm]} center distanceFactor={11}>
            <div className="stl-label">Top Face Sheet (Al 6061-T6, 1 mm)</div>
          </Html>
        )}
      </mesh>

      {/* Simulated Scenario Indicator Overlay */}
      {twinMode && snapshot?.abnormal_zone && (
        <mesh
          ref={pulseRef}
          position={[
            snapshot.abnormal_zone.x_mm,
            snapshot.abnormal_zone.y_mm,
            8.2 + explodeMm,
          ]}
        >
          <ringGeometry
            args={[
              snapshot.abnormal_zone.radius_mm * 0.55,
              snapshot.abnormal_zone.radius_mm,
              32,
            ]}
          />
          <meshBasicMaterial
            color={snapshot.scenario === "abnormal_damage" ? "#dc2626" : "#f59e0b"}
            side={THREE.DoubleSide}
            transparent
            opacity={0.78}
          />
        </mesh>
      )}
    </group>
  );
};

export const Panel3DViewer: React.FC<Panel3DViewerProps> = ({
  snapshot = null,
  exploded = false,
  explodeDistanceMm = 32,
  showLabels = false,
  selectedComponent = "all",
  onSelectComponent,
  height = 380,
  twinMode = false,
}) => {
  const [hasError, setHasError] = useState(false);

  return (
    <div
      style={{
        position: "relative",
        height,
        width: "100%",
        borderRadius: 10,
        overflow: "hidden",
        border: "1px solid #cbd5e1",
        background: "linear-gradient(180deg, #0f172a 0%, #1e293b 100%)",
      }}
    >
      <style>{`
        .stl-label {
          background: rgba(15, 23, 42, 0.9);
          color: #f8fafc;
          border: 1px solid rgba(148, 163, 184, 0.45);
          padding: 3px 8px;
          border-radius: 6px;
          font-size: 11px;
          white-space: nowrap;
          font-weight: 600;
          pointer-events: none;
        }
      `}</style>

      {hasError ? (
        <div style={{ color: "#f8fafc", padding: 24 }}>
          Unable to load 3D STL meshes.
        </div>
      ) : (
        <Canvas
          camera={{ position: [5.6, 4.3, 6.4], fov: 42 }}
          onCreated={() => setHasError(false)}
        >
          <ambientLight intensity={0.8} />
          <directionalLight position={[8, 12, 8]} intensity={1.25} />
          <directionalLight position={[-8, -6, -6]} intensity={0.5} />
          <gridHelper args={[14, 14, "#334155", "#1e293b"]} position={[0, -1.1, 0]} />
          <Suspense fallback={null}>
            <PanelMeshes
              snapshot={snapshot}
              exploded={exploded}
              explodeDistanceMm={explodeDistanceMm}
              showLabels={showLabels}
              selectedComponent={selectedComponent}
              onSelectComponent={onSelectComponent}
              twinMode={twinMode}
            />
          </Suspense>
          <OrbitControls enableDamping dampingFactor={0.08} />
        </Canvas>
      )}

      <div
        style={{
          position: "absolute",
          bottom: 8,
          left: 10,
          right: 10,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          pointerEvents: "none",
          gap: 8,
          flexWrap: "wrap",
        }}
      >
        <span
          style={{
            background: "rgba(15, 23, 42, 0.78)",
            color: "#cbd5e1",
            padding: "3px 8px",
            borderRadius: 6,
            fontSize: "0.72rem",
          }}
        >
          Drag: Rotate • Scroll: Zoom • Click layer to inspect
        </span>
        {twinMode && snapshot && (
          <span
            style={{
              background: "rgba(30, 58, 138, 0.85)",
              color: "#eff6ff",
              padding: "3px 8px",
              borderRadius: 6,
              fontSize: "0.72rem",
              fontWeight: 600,
            }}
          >
            Visual exaggeration active (not FEA) • Disp: {snapshot.displacement_mm.toFixed(4)} mm
          </span>
        )}
      </div>
    </div>
  );
};
