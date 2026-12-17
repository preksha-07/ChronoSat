# ChronoSat
**Development of a Digital Twin Software for Material Behaviour Analysis and Structural Health Monitoring of a Lightweight Satellite Panel**

ChronoSat is an integrated engineering software tool combining **Material Science alloy evaluation**, **3D CAD visualization**, an **Experiment Workbench (Manual Experiment Mode & Scenario Simulation Mode)**, **1D analytical material behaviour formulas**, **rule-based structural health monitoring**, **Scikit-learn Isolation Forest anomaly detection**, and **SQLite historical analytics**.

> **Engineering Scope Notice:** ChronoSat uses simplified 1D engineering models and simulated sensor measurements for education and early-stage concept evaluation. It is not a certified flight monitoring system or a replacement for physical testing and Finite Element Analysis (FEA).

---

## Navigation Structure (9 Modules)
1. **Overview Dashboard** — Purpose of ChronoSat, application scope, live KPIs, 3D preview, and recent alerts.
2. **Material Library** — Al 6061-T6 vs. Al 5052-H32 vs. Al 5052-H39 Honeycomb Core (12 attributes each), trade-offs, geometry rationale, and face-sheet mass/thermal explorer.
3. **CAD Model Viewer** — Interactive 300 × 200 × 15 mm sandwich panel with component selection, labels, and assembled/exploded view.
4. **Engineering Workbench** — Primary manual engineering investigation (material, geometry, temperatures, force, area, vibration, separate measurement inputs, save/load experiments) plus optional **Simulation and Scenario Testing**.
5. **Material Behaviour** — Transparent calculations ($\Delta L = \alpha L \Delta T$, Mass, Stress, Strain, Vibration RMS) with live workbench sync and geometry explorer.
6. **Digital Twin** — Synchronized 3D panel with interactive layer inspection, visual exaggeration notice, and live trends.
7. **Health & ML Monitoring** — Explainable comparison of Rule-Based Thresholds vs. Isolation Forest, including manual ML execution.
8. **Analytics** — Time-series graphs plus Saved Manual Experiments vs. Predefined Scenarios comparison.
9. **Alerts & History** — SQLite-persisted Simulation Runs, Alert Records, and Stored Sensor Readings.

---

## Quick Start Instructions

### 1. Start FastAPI Backend (`http://127.0.0.1:8000`)
```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Start React Frontend (`http://localhost:5173`)
```powershell
cd frontend
npm install
npm run dev
```

### 3. Run Automated Tests & Build
```powershell
python -m pytest backend/tests -v
cd frontend
npm run build
```
