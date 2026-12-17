# ChronoSat Student Learning and Implementation Guide (Module-by-Module)
**Audience:** Second-Year Computer Science Students Studying Material Science

This guide explains all **9 ChronoSat modules**, the exact files implementing each module, how data flows through them, how to test them, and how to explain them in viva.

---

## Module 1: Overview Dashboard
- **What it does:** Presents **Purpose of ChronoSat**, **Where ChronoSat Can Be Used**, four live KPI cards, a synchronized 3D preview, recent alerts, and quick navigation.
- **Why required:** Explains the engineering purpose immediately on startup and summarizes panel condition from one atomic SQLite snapshot (`GET /api/dashboard`).
- **Files:** `frontend/src/pages/OverviewDashboard.tsx`, `backend/app/api/routes.py` (`get_dashboard`).

## Module 2: Material Library
- **What it does:** Presents 12 structured attributes for **Al 6061-T6**, **Al 5052-H32**, and **Al 5052-H39 Honeycomb Core** (`1/8-5052-0.001`), trade-offs, skin-vs-core roles, rectangular panel rationale, and an interactive **Face-Sheet & Geometry Explorer**.
- **Files:** `backend/app/materials/catalog.py`, `frontend/src/pages/MaterialLibrary.tsx`.

## Module 3: CAD Model Viewer
- **What it does:** Renders the `300 × 200 × 15 mm` 3-component STL assembly (`Top_Face_Sheet_6061_T6`, `Honeycomb_Core_5052`, `Bottom_Face_Sheet_6061_T6`) with orbit/zoom/pan, layer selection, 3D labels, and assembled/exploded views.
- **Files:** `cad/fusion360_honeycomb_panel.py`, `cad/generate_panel_meshes.py`, `frontend/src/components/Panel3DViewer.tsx`, `frontend/src/pages/CadModelViewer.tsx`.

## Module 4: Experiment Workbench (Mode A & Mode B)
- **What it does:**
  - **Mode A (Manual Experiment Mode):** Separates Operating Conditions (temperature, force, area, vibration acceleration/frequency, geometry, alloy) from Simulated Sensor Measurements (auto-derived or manually overridden). Supports `Apply Experiment`, `Update Readings`, `Run ML Analysis`, `Save Experiment`, `Reset Inputs`, and `Clear Experiment`.
  - **Mode B (Scenario Simulation Mode):** Runs repeatable scenarios (`normal`, `high_temperature`, `high_vibration`, `abnormal_damage`) with `Start`, `Pause`, `Step Forward` (showing $\Delta T$, $\Delta \text{Vib}$, $\Delta \text{Disp}$), and `Reset`.
- **Files:** `backend/app/simulation/engine.py`, `backend/app/api/routes.py`, `frontend/src/pages/ExperimentWorkbench.tsx`.

## Module 5: Material Behaviour Analysis
- **What it does:** Evaluates Thermal Expansion ($\Delta L = \alpha L \Delta T$), Mass ($\rho V$), Nominal Stress ($F/A$), Strain ($\Delta L/L + \sigma/E$), and Vibration RMS ($\sqrt{\text{mean}(x^2)}$) with live waveform $x(t)$ plot, units, assumptions, and workbench synchronization.
- **Files:** `backend/app/calculations/mechanics.py`, `frontend/src/pages/MaterialBehaviour.tsx`.

## Module 6: Digital Twin
- **What it does:** Synchronizes the 3D panel with active Mode A or Mode B state (temperature tinting, visually exaggerated motion with numerical displacement displayed separately, interactive layer selection for Top/Core/Bottom, and synchronized Plotly trends).
- **Files:** `frontend/src/pages/DigitalTwin.tsx`, `frontend/src/components/Panel3DViewer.tsx` (`twinMode={true}`).

## Module 7: Health & ML Monitoring
- **What it does:** Contrasts **Rule-Based Monitoring** (8 configurable SQLite thresholds across `Healthy`/`Warning`/`Abnormal`) with **Scikit-learn Isolation Forest** (600-sample normal baseline, 5 standardized features, Z-score chart, manual **Run Anomaly Analysis** button, and explicit explanation of why outputs differ).
- **Files:** `backend/app/monitoring/rules.py`, `backend/app/monitoring/ml_detector.py`, `frontend/src/pages/HealthAndMLMonitoring.tsx`.

## Module 8: Analytics
- **What it does:** Plots Temperature, Vibration RMS, Displacement, Rule Health, and ML Anomaly Score over time with source/category filters, and compares **Saved Manual Experiments** side-by-side against **Predefined Scenarios** using Pandas aggregation.
- **Files:** `backend/app/api/routes.py` (`get_analytics_history`), `frontend/src/pages/Analytics.tsx`.

## Module 9: Alerts & History
- **What it does:** Displays SQLite-persisted `SimulationRun` logs, filterable `AlertRecord` entries, and the latest `SensorReading` records.
- **Files:** `backend/app/models.py`, `frontend/src/pages/AlertsAndHistory.tsx`.
