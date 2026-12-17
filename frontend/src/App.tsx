import React, { useCallback, useEffect, useState } from "react";
import { api } from "./api/client";
import type { DashboardResponse, ModuleKey } from "./types";
import { Sidebar } from "./components/Sidebar";
import { TopBar } from "./components/TopBar";
import { OverviewDashboard } from "./pages/OverviewDashboard";
import { MaterialLibrary } from "./pages/MaterialLibrary";
import { CadModelViewer } from "./pages/CadModelViewer";
import { EngineeringWorkbench } from "./pages/EngineeringWorkbench";
import { MaterialBehaviour } from "./pages/MaterialBehaviour";
import { DigitalTwin } from "./pages/DigitalTwin";
import { HealthAndMLMonitoring } from "./pages/HealthAndMLMonitoring";
import { Analytics } from "./pages/Analytics";
import { AlertsAndHistory } from "./pages/AlertsAndHistory";

const MODULE_TITLES: Record<ModuleKey, string> = {
  dashboard: "Overview Dashboard",
  materials: "Material Library",
  cad: "CAD Model Viewer",
  workbench: "Engineering Workbench",
  behaviour: "Material Behaviour",
  twin: "Digital Twin",
  monitoring: "Health & ML Monitoring",
  analytics: "Analytics",
  alerts: "Alerts & History",
};

export function App() {
  const [activeModule, setActiveModule] = useState<ModuleKey>("dashboard");
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  const fetchDashboard = useCallback(async () => {
    try {
      const data = await api.getDashboard();
      setDashboard(data);
      setApiError(null);
    } catch (err: any) {
      setApiError(err.message || "Unable to connect to ChronoSat FastAPI backend.");
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  useEffect(() => {
    if (!dashboard?.latest?.running) return;
    const timer = window.setInterval(fetchDashboard, 900);
    return () => window.clearInterval(timer);
  }, [dashboard?.latest?.running, fetchDashboard]);

  const snapshot = dashboard?.latest ?? null;

  return (
    <div className="app-shell">
      <Sidebar active={activeModule} onSelect={setActiveModule} />
      <div className="main-area">
        <TopBar
          title={MODULE_TITLES[activeModule]}
          snapshot={snapshot}
          activeModule={activeModule}
          onOpenWorkbench={() => setActiveModule("workbench")}
        />

        <main className="page-content">
          {apiError && (
            <div className="warning-banner" style={{ marginBottom: 16 }}>
              <strong>Backend Connection Error:</strong> {apiError}
            </div>
          )}

          {activeModule === "dashboard" && (
            <OverviewDashboard dashboard={dashboard} onNavigate={setActiveModule} />
          )}
          {activeModule === "materials" && <MaterialLibrary />}
          {activeModule === "cad" && <CadModelViewer />}
          {activeModule === "workbench" && (
            <EngineeringWorkbench snapshot={snapshot} onRefresh={fetchDashboard} />
          )}
          {activeModule === "behaviour" && <MaterialBehaviour snapshot={snapshot} />}
          {activeModule === "twin" && (
            <DigitalTwin snapshot={snapshot} onRefresh={fetchDashboard} onNavigate={setActiveModule} />
          )}
          {activeModule === "monitoring" && (
            <HealthAndMLMonitoring snapshot={snapshot} onRefresh={fetchDashboard} />
          )}
          {activeModule === "analytics" && <Analytics snapshot={snapshot} />}
          {activeModule === "alerts" && <AlertsAndHistory snapshot={snapshot} />}
        </main>
      </div>
    </div>
  );
}

export default App;
