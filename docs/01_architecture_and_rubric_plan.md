# Architecture, Module Breakdown, and Academic Rubric Plan

## 1. Project Overview
- **Title:** Development of a Simulation-Based Digital Twin for Material Behaviour and Health Monitoring of a Lightweight Satellite Panel
- **Nature of System:** Software-only, simulation-driven prototype for academic demonstration (2nd-year Computer Science + Material Science interdisciplinary project).
- **Important Honesty Statement:** All sensor data, telemetry, environmental loads, and anomaly indicators are synthetically generated using simplified engineering models. No physical hardware, real satellite telemetry, or certified aerospace FEA solver is used.

---

## 2. Evaluation Rubric Inspection & Requirement Mapping (40 Marks Total)

> **Inspection Note:** No separate external rubric document was present in the project workspace (`c:\Users\preks\Desktop\M.Sc el`). Therefore, the project is mapped directly to the three evaluation phases and criteria specified in Section 12 of the Master Project Requirements. Individual sub-criteria weightings are intentionally not fabricated where not officially specified.

| Evaluation Phase | Rubric Criteria | Mapped Project Features & Deliverables | Implementation Location |
|---|---|---|---|
| **Phase I** | Problem Definition | Clear framing of lightweight satellite structural weight vs. stiffness/thermal challenge, software-only digital twin scope | `AboutProject.tsx`, `docs/03_complete_project_report.md` |
| **Phase I** | Objectives | 11 measurable objectives covering material selection, CAD, calculations, simulation, digital twin, rule-based + ML monitoring, and testing | `AboutProject.tsx`, `docs/03_complete_project_report.md` |
| **Phase I** | Methodology | 15-step sequential engineering workflow linking Material Science -> CAD -> Calculations -> Simulation -> Backend/DB -> Frontend/3D -> Monitoring/ML -> Testing | `AboutProject.tsx`, `docs/03_complete_project_report.md` |
| **Phase I** | Methodology Flowchart | High-resolution generated methodology flowchart matching exact workflow | `docs/diagrams/methodology_flowchart.png` |
| **Phase II** | Project Execution | Full-stack FastAPI + SQLite + React/TypeScript + Three.js implementation with modular codebase | `backend/`, `frontend/` |
| **Phase II** | Tools and Techniques | Autodesk Fusion 360 Python API, NumPy/Pandas engineering math, Scikit-learn Isolation Forest, Plotly, React Three Fiber, SQLAlchemy | `cad/`, `backend/`, `frontend/` |
| **Phase II** | Partial Results | Verified alloy comparison (Al 6061-T6 vs Al 5052-H32 + 5052 honeycomb), CAD STL meshes, formula outputs, initial simulation runs | `MaterialLibrary.tsx`, `CadModelViewer.tsx`, `MaterialBehaviour.tsx` |
| **Phase II** | Evidence of Implementation Progress | Automated unit/API/integration test reports, Fusion 360 script, database schema, working endpoints | `backend/tests/`, `cad/` |
| **Phase III** | Complete Prototype Demonstration | End-to-end live web application across all 10 interactive modules with synchronized 3D Digital Twin | `frontend/src/pages/*` |
| **Phase III** | Results and Discussion | Scenario comparison across Normal, High Temperature, High Vibration, and Abnormal/Damage-like states; rule-based vs Isolation Forest comparison | `Analytics.tsx`, `HealthAndMLMonitoring.tsx`, `docs/03_complete_project_report.md` |
| **Phase III** | Project Report | Complete 24-section academic report with actual test metrics, formulas, assumptions, and limitations | `docs/03_complete_project_report.md`, `docs/Satellite_Panel_Digital_Twin_Report.docx` |
| **Phase III** | Poster and PPT | Academic PowerPoint deck (`.pptx`) + printable poster layout + Viva & Learning Guides | `docs/Satellite_Panel_Digital_Twin_Presentation.pptx`, `docs/06_academic_poster.md`, `docs/04_viva_preparation_guide.md`, `docs/05_learning_and_implementation_guide.md` |

---

## 3. Panel Reference Geometry & Material Design
- **Panel Envelope:** `300 mm × 200 mm × 15.0 mm` (representative small-satellite / CubeSat-class structural panel)
  - **Top Face Sheet:** `300 mm × 200 mm × 1.0 mm` — **Aluminium 6061-T6**
  - **Honeycomb Core:** `300 mm × 200 mm × 13.0 mm` — **Aluminium 5052 Honeycomb Core** (hexagonal cell geometry; effective out-of-plane/in-plane properties explicitly separated from solid alloy properties)
  - **Bottom Face Sheet:** `300 mm × 200 mm × 1.0 mm` — **Aluminium 6061-T6**

---

## 4. Module Breakdown (10 Frontend Modules + Backend Services)
1. **Module 1: Overview Dashboard** — Summary KPIs, live 3D twin preview, health badge, simulation count, anomaly count, recent alerts, quick module links.
2. **Module 2: Material Library** — Al 6061-T6 vs Al 5052-H32 solid alloys, effective 5052 honeycomb core, property definitions, comparison charts/tables, engineering selection rationale, verified references.
3. **Module 3: CAD Model Viewer** — Interactive React Three Fiber viewer loading separate Top Sheet, Honeycomb Core, and Bottom Sheet STL meshes (`cad/generate_panel_meshes.py` + `cad/fusion360_honeycomb_panel.py`), assembled/exploded toggle, component isolation & labels, dimension inspector.
4. **Module 4: Sensor Simulation** — Controls for Start/Pause/Reset, 4 scenarios (`normal`, `high_temperature`, `high_vibration`, `abnormal_damage`), speed multiplier, noise/load parameters.
5. **Module 5: Material Behaviour Analysis** — Live & scenario-comparative calculations for Thermal Expansion (`ΔL = α·L·ΔT`), Mass (`ρ·V`), Stress (`F/A`), Strain (`ΔL/L`), and Vibration RMS (`√(mean(x²))`) with inputs, formulas, units, assumptions, and interpretations.
6. **Module 6: Digital Twin** — Real-time synchronized 3D panel reflecting backend temperature color mapping, exaggerated vibration/thermal deformation (explicitly labeled as visual exaggeration), abnormal-region visual marker (explicitly labeled as simulated scenario indicator), live telemetry, and synchronized Plotly charts.
7. **Module 7: Health Monitoring & AI Anomaly Detection** — Side-by-side Rule-Based Monitoring (Healthy / Warning / Abnormal with editable demonstration thresholds) and Scikit-learn Isolation Forest (trained on synthetic normal data, scoring multi-feature telemetry tuples without claiming confirmed physical damage).
8. **Module 8: Analytics** — Multi-trace interactive Plotly time-series charts (Temperature, Vibration, Displacement, Health timeline, Anomaly score timeline) and run-to-run scenario comparisons.
9. **Module 9: Alerts & History** — SQLite-backed simulation run log and alert history table with filtering and CSV/inspection support.
10. **Module 10: About Project** — Complete academic summary: problem statement, motivation, objectives, material selection, methodology, architecture, tech stack, limitations, and future scope.

---

## 5. Technical Dependencies & Risks
| Risk / Dependency | Mitigation |
|---|---|
| Fusion 360 is a separate desktop CAD application | Provide complete Fusion 360 Python API script (`cad/fusion360_honeycomb_panel.py`) + instructions AND a deterministic Python STL/STEP generator (`cad/generate_panel_meshes.py`) producing matching 3-part STL meshes in `frontend/public/models/` so the web viewer works immediately. |
| Browser cannot natively render `.step` files in Three.js | Export both `.step` (CAD exchange) and `.stl` (Three.js `STLLoader`) with identical geometry and coordinate origins. |
| Single-reading consistency across Dashboard, Twin, Rules, and ML | Compute and persist a single atomic `TelemetryTick` inside the backend simulation step; store it in SQLite and serve the exact same latest snapshot to all endpoints. |
| Confusing demonstration thresholds or Isolation Forest anomalies with real aerospace diagnosis | Enforce explicit UI disclaimers and documentation labels throughout all monitoring, twin, and report views. |
