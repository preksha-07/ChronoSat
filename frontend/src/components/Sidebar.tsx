import React from "react";
import {
  Activity,
  AlertTriangle,
  Box,
  Cpu,
  FlaskConical,
  Gauge,
  Layers,
  LayoutDashboard,
  LineChart,
  ShieldAlert,
} from "lucide-react";
import type { ModuleKey } from "../types";

interface SidebarProps {
  active: ModuleKey;
  onSelect: (m: ModuleKey) => void;
}

const NAV_ITEMS: { key: ModuleKey; label: string; icon: React.ReactNode }[] = [
  { key: "dashboard", label: "1. Overview Dashboard", icon: <LayoutDashboard size={17} /> },
  { key: "materials", label: "2. Material Library", icon: <Layers size={17} /> },
  { key: "cad", label: "3. CAD Model Viewer", icon: <Box size={17} /> },
  { key: "workbench", label: "4. Engineering Workbench", icon: <FlaskConical size={17} /> },
  { key: "behaviour", label: "5. Material Behaviour", icon: <Gauge size={17} /> },
  { key: "twin", label: "6. Digital Twin", icon: <Cpu size={17} /> },
  { key: "monitoring", label: "7. Health & ML Monitoring", icon: <ShieldAlert size={17} /> },
  { key: "analytics", label: "8. Analytics", icon: <LineChart size={17} /> },
  { key: "alerts", label: "9. Alerts & History", icon: <AlertTriangle size={17} /> },
];

export const Sidebar: React.FC<SidebarProps> = ({ active, onSelect }) => {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <Activity size={20} color="#60a5fa" />
          <h1>ChronoSat</h1>
        </div>
        <p>Material Behaviour &amp; SHM Software</p>
      </div>

      <nav style={{ flex: 1 }}>
        {NAV_ITEMS.map((item) => (
          <button
            key={item.key}
            className={`nav-item ${active === item.key ? "active" : ""}`}
            onClick={() => onSelect(item.key)}
          >
            {item.icon}
            <span>{item.label}</span>
          </button>
        ))}
      </nav>
    </aside>
  );
};
