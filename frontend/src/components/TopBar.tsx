import React from "react";
import { FlaskConical } from "lucide-react";
import type { ModuleKey, TelemetrySnapshot } from "../types";
import { StatusBadge } from "./StatusBadge";

interface TopBarProps {
  title: string;
  snapshot: TelemetrySnapshot | null;
  onOpenWorkbench: () => void;
  activeModule: ModuleKey;
}

export const TopBar: React.FC<TopBarProps> = ({
  title,
  snapshot,
  onOpenWorkbench,
  activeModule,
}) => {
  const contextLabel =
    snapshot?.source_mode === "manual_experiment"
      ? `Investigation: ${snapshot.experiment_name}`
      : `Scenario Test: ${snapshot?.scenario.replace("_", " ") ?? "normal"}`;

  return (
    <header className="topbar">
      <div>
        <div style={{ fontSize: "1.05rem", fontWeight: 700 }}>{title}</div>
        <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
          ChronoSat • Al 6061-T6 / 5052 Honeycomb Satellite Panel (300 × 200 × 15 mm)
        </div>
      </div>

      <div className="topbar-meta">
        {snapshot && (
          <>
            <span className="badge badge-info">{contextLabel}</span>
            <StatusBadge status={snapshot.health_status} />
            <StatusBadge status={`ML: ${snapshot.ml_label}`} />
          </>
        )}

        {activeModule !== "workbench" && (
          <button className="btn btn-primary" onClick={onOpenWorkbench}>
            <FlaskConical size={15} /> Configure Experiment
          </button>
        )}
      </div>
    </header>
  );
};
