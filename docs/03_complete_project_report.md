# ChronoSat — Complete Project Report
**Development of a Digital Twin Software for Material Behaviour Analysis and Structural Health Monitoring of a Lightweight Satellite Panel**

---

## 1. Title Page
- **Software Name:** **ChronoSat**
- **Project Title:** Development of a Digital Twin Software for Material Behaviour Analysis and Structural Health Monitoring of a Lightweight Satellite Panel
- **Academic Level:** Second-Year Computer Science & Material Science Interdisciplinary Project
- **Primary Panel Design:** Aluminium 6061-T6 Face Sheets + Aluminium 5052-H39 Honeycomb Core (`300 × 200 × 15 mm`)

---

## 2. Abstract
**ChronoSat** is an integrated engineering software tool developed to investigate material behaviour and monitor the structural condition of a lightweight satellite panel. Spacecraft panels require high bending stiffness at minimal mass to survive launch acoustics and orbital thermal cycling. An aluminium honeycomb sandwich panel (`300 × 200 × 15 mm`) comprising two `1.0 mm` **Aluminium 6061-T6** face sheets and a `13.0 mm` **Aluminium 5052-H39** honeycomb core (`1/8-5052-0.001`) was selected over solid plates and **Aluminium 5052-H32** skins, achieving an **~84.4% mass reduction** (`0.3802 kg` vs. `2.430 kg`). A 3-component 3D CAD assembly was automated via the **Autodesk Fusion 360 Python API** and paired with matching binary STL meshes rendered in **React Three Fiber**. The **FastAPI** backend powers an **Experiment Workbench** with both **Manual Experiment Mode** (separating user-configured operating conditions from simulated sensor measurements) and **Scenario Simulation Mode**, alongside transparent 1D mechanics calculations, configurable **rule-based monitoring**, and **Scikit-learn Isolation Forest** anomaly detection stored in **SQLite**.

---

## 3. Introduction & Purpose of ChronoSat
Satellite structural panels support avionics and payloads while minimizing launch mass. Studying how material properties, operating loads, simulated measurements, and monitoring algorithms interact normally requires fragmented CAD, FEA, and telemetry tools. **ChronoSat** brings these stages together into one cohesive interactive web environment so users can configure manual experiments, inspect component roles, compare materials, and contrast rule-based thresholds with unsupervised anomaly detection.

---

## 4. Problem Statement
Solid metallic plates are prohibitively heavy for spacecraft, whereas honeycomb sandwich panels combine distinct face-sheet and cellular-core behaviours that are difficult for second-year students to explore without integrated tooling. ChronoSat addresses the need for an accessible engineering tool that connects:
1. Verified Material Science property trade-offs;
2. Component-level 3D CAD inspection of a representative rectangular sandwich panel;
3. User-configurable experiments alongside repeatable reference scenarios; and
4. Transparent 1D analytical formulas coupled to explainable rule-based and ML monitoring.

---

## 5. Motivation & Novelty (Existing Systems vs. ChronoSat)
Digital twins, honeycomb panels, and Isolation Forest are established engineering concepts. ChronoSat's contribution lies in **integrating** material selection, component-level CAD, manual experiment configuration, repeatable scenarios, analytical calculations, rule-based monitoring, Isolation Forest ML, 3D digital twin visualization, and historical comparison into one accessible educational engineering workflow.

| System / Reference | Organisation / Authors | Capabilities & Scope | Relation & Difference vs. ChronoSat |
|---|---|---|---|
| **NASA Digital Twin / IVHM Framework** | E. H. Glaessgen & D. S. Stargel, NASA Langley / AFOSR (AIAA 2012-1818) | Ultra-high-fidelity multiphysics vehicle twin integrating manufacturing history, fleet data, and onboard IVHM sensors for flight prognostics | Defines the foundational aerospace Digital Twin concept; ChronoSat adapts the closed-loop virtual-model + sensor-monitoring pattern for accessible educational study without flight hardware. |
| **Ansys Twin Builder** | Ansys Inc. | System-level digital twin platform using FEA/CFD Reduced-Order Models (ROMs) and IoT telemetry feeds | Commercial industrial ROM platform; ChronoSat replaces proprietary FEA ROMs with transparent 1D Python/NumPy formulas suited for 2nd-year engineering learning. |
| **Siemens Simcenter 3D / ROM** | Siemens Digital Industries Software | Full-field 3D structural dynamics, vibroacoustic launch simulation, and thermo-elastic ROM authoring | Enterprise spacecraft design suite; ChronoSat focuses on interactive component visualization and explicit formula transparency rather than certified launch qualification. |
| **Honeycomb Sandwich SHM (Lamb-Wave / PZT)** | NASA NTRS / Academic Aerospace SHM Studies | Embedded piezoelectric sensors and inverse FEM / guided waves for detecting skin-core debonding | Physical laboratory NDE/SHM research; ChronoSat simulates multi-sensor telemetry and contrasts threshold rules vs. statistical Isolation Forest outliers in software. |
| **ChronoSat (This Project)** | Student Team (2nd-Year CS + Material Science) | 9-module full-stack prototype unifying Alloy Library, 3-part STL CAD, Manual Experiment Workbench, 4 Scenarios, 1D Math, Rules, and Isolation Forest | Integrated, zero-hardware educational engineering tool—explicitly non-FEA and non-flight-certified. |

---

## 6. Objectives
1. Build a 3-component lightweight aluminium honeycomb satellite panel CAD model and interactive viewer.
2. Compare Al 6061-T6 and Al 5052-H32 face sheets alongside Al 5052-H39 honeycomb core using verified datasheets.
3. Implement an Experiment Workbench supporting both Manual Experiment Mode and Scenario Simulation Mode.
4. Compute transparent 1D material behaviour formulas ($\Delta L$, mass, stress, strain, vibration RMS).
5. Synchronize a 3D Digital Twin, SQLite persistence, configurable rule-based monitoring, Isolation Forest anomaly detection, and comparative analytics across all 9 modules.

---

## 7. Material Science Fundamentals & Justification

| Property | Units | Al 6061-T6 (Selected Face) | Al 5052-H32 (Candidate Face) | Al 5052-H39 Core (`1/8-5052-0.001`) |
|---|---|---|---|---|
| Density ($\rho$) | $\text{kg/m}^3$ | `2700` | `2680` | `72.1` (effective bulk) |
| Young's / Compressive Modulus | $\text{GPa}$ / $\text{MPa}$ | `68.9 GPa` | `70.3 GPa` | `1034 MPa` (out-of-plane $E_c$) |
| Poisson's Ratio ($\nu$) | - | `0.33` | `0.33` | Orthotropic (not single constant) |
| Yield / Comp. Strength | $\text{MPa}$ | `276` (tensile yield) | `193` (tensile yield) | `3.93` (stabilized compressive) |
| CTE ($\alpha$) | $\mu\text{m}/(\text{m}\cdot^\circ\text{C})$ | `23.6` | `23.8` | `~23.8` (base foil ref) |
| Thermal Conductivity ($k$) | $\text{W}/(\text{m}\cdot\text{K})$ | `167` | `138` | `~4.0` *(demo estimate)* |

**Trade-Off Selection:** Al 6061-T6 is selected for the flat face sheets because it provides **+43% higher yield strength** (`276` vs. `193 MPa`) and **+21% higher thermal conductivity** (`167` vs. `138 W/(m·K)`) at virtually the same density (`2700` vs. `2680 kg/m³`) and matching CTE (`23.6` vs. `23.8 µm/(m·°C)`). Al 5052-H39 is used as the cellular honeycomb core (`~97.3%` void space), reducing sandwich mass to `0.3802 kg` vs. `2.430 kg` for a solid 15 mm plate (`~84.4%` mass savings).

![Material and Mass Summary](diagrams/material_and_scenario_summary.png)

---

## 8. Rectangular Panel Geometry Rationale (300 × 200 × 15 mm)
A flat rectangular sandwich panel (`300 × 200 × 15 mm`: two `1.0 mm` skins + `13.0 mm` core) represents a standard small-satellite equipment deck or CubeSat-class side structural panel. While not all spacecraft panels are rectangular (cylindrical adapters and octagonal decks also exist), a rectangular panel keeps analytical thermal expansion ($\Delta L = \alpha L \Delta T$) and axial cross-sectional area ($A = 2 W t_f$) transparent and verifiable. ChronoSat also includes a geometry dimension explorer to examine how changing length, width, and thicknesses affects mass and thermal expansion calculations.

---

## 9. CAD Design & Web Integration
- **Fusion 360 Script (`cad/fusion360_honeycomb_panel.py`):** Builds `Top_Face_Sheet_6061_T6`, `Honeycomb_Core_5052`, and `Bottom_Face_Sheet_6061_T6` via `adsk.core` / `adsk.fusion` and exports `.step` and `.stl` when run inside Autodesk Fusion 360 (not executed inside Fusion 360 desktop in this environment; native `.step` export requires running inside Fusion 360).
- **Pre-Generated STL Meshes (`cad/generate_panel_meshes.py`):** Independently generated matching binary `.stl` meshes (`15,840` triangles total; `16.0 mm` macro-scaled visual hexagonal cells) in `frontend/public/models/` so interactive Three.js layer inspection works out of the box.

---

## 10. Methodology & System Architecture
ChronoSat uses a 9-module React + TypeScript + Vite + React Three Fiber + Plotly frontend communicating with a FastAPI + NumPy + Pandas + Scikit-learn + SQLite/SQLAlchemy backend.

![Methodology Flowchart](diagrams/methodology_flowchart.png)

![System Architecture](diagrams/system_architecture.png)

---

## 11. Experiment Workbench (Mode A & Mode B) & Material Calculations
- **Mode A (Manual Experiment Mode):** Separates **Operating Conditions** (`ambient_temp_c`, `panel_temp_c`, `applied_force_n`, `applied_area_m2`, `vibration_accel_ms2`, `vibration_freq_hz`, dimensions, alloy) from **Simulated Sensor Measurements** (derived from the model or manually overridden). Users can `Apply Experiment`, `Update Readings`, `Run ML Analysis`, `Save Experiment`, `Reset Inputs`, or `Clear Experiment`.
- **Mode B (Scenario Simulation Mode):** Runs repeatable reference scenarios (`normal`, `high_temperature`, `high_vibration`, `abnormal_damage`) with **Start**, **Pause**, **Step Forward** (showing step-by-step deltas), **Reset**, and speed/noise sliders—without overwriting Mode A manual settings.
- **Material Calculations (`backend/app/calculations/mechanics.py`):**
  - Thermal Expansion: $\Delta L = \alpha \times L \times \Delta T$ (e.g., at $80\,^\circ\text{C}$ vs $20\,^\circ\text{C}$, $\Delta L = 0.4248\text{ mm}$).
  - Mass: $m_{\text{total}} = \rho_{\text{face}} V_{\text{faces}} + \rho_{\text{core,eff}} V_{\text{core}} = 0.3802\text{ kg}$.
  - Nominal Stress: $\sigma = F / A$ (e.g., $500\text{ N} / 4 \times 10^{-4}\text{ m}^2 = 1.25\text{ MPa}$).
  - Strain: $\varepsilon = \Delta L / L + \sigma / E$ ($\mu\varepsilon$).
  - Vibration RMS: $\text{RMS} = \sqrt{\text{mean}(x^2)}$.

![Data Flow Diagram](diagrams/data_flow_diagram.png)

---

## 12. Digital Twin, Rule-Based Monitoring & Isolation Forest ML
- **Interactive 3D Digital Twin:** Users inspect Top Face Sheet, Honeycomb Core, and Bottom Face Sheet, toggle Assembled/Exploded views, and see temperature tinting and visually exaggerated motion (never presented as FEA contours).
- **Rule-Based Monitoring:** Evaluates Temperature, Vibration RMS, and Displacement against SQLite-configurable demonstration thresholds (`Healthy`, `Warning`, `Abnormal`).
- **Isolation Forest (`Scikit-learn`):** Trained on `600` normal baseline samples across 5 standardized features. Flags statistical outliers (`Anomaly` when decision score `< 0`) and displays per-feature Z-score contributions. Explains clearly why rules and ML can differ and why an anomaly is not proof of physical damage.

---

## 13. Applications & Practical Relevance
- **Current Supported Uses:** Aerospace and Material Science undergraduate education, honeycomb sandwich panel mass/thermal demonstrations, digital twin workflow learning, and early-stage conceptual trade-offs.
- **Future Potential Uses (With Hardware & Validated Solvers):** Benchtop accelerometer/thermocouple/strain-gauge DAQ integration, reduced-order FEA surrogate mapping, and multi-panel spacecraft bus monitoring.

---

## 14. Results, Testing & Validation
- **Pytest Suite (`backend/tests/`):** All unit, ML, manual experiment, scenario, validation, and database tests verified passing (`test_calculations.py`, `test_ml_detector.py`, `test_api.py`).
- **Frontend Production Build:** `tsc -b && vite build` passed cleanly with zero TypeScript errors.
- **Observed Multi-Scenario Capture:** `normal` (`0/12` anomalies, avg `33.12 °C`, `1.09 m/s²`), `high_temperature` (`11/11`, avg `93.46 °C`), `high_vibration` (`11/11`, avg `8.81 m/s²`), and `abnormal_damage` (`11/11`, avg `92.38 °C`, `9.44 m/s²`, `1.5012 mm`).

![Observed Scenario Simulation Results](diagrams/scenario_simulation_results.png)

---

## 15. Limitations & Conclusion
ChronoSat is an educational software prototype using simplified 1D analytical formulas, synthetic/user-entered measurements, demonstration thresholds, and statistical anomaly detection (not FEA or flight-certified SHM). Within that scope, ChronoSat successfully integrates Material Science, CAD, interactive experimentation, and intelligent monitoring into a cohesive engineering tool.

---

## 16. References
1. ASM Aerospace Specification Metals / MatWeb — *Aluminum 6061-T6* (`MA6061T6`) & *Aluminum 5052-H32* (`MA5052H32`).
2. Hexcel Corporation — *HexWeb® Honeycomb Attributes and Properties (TSB 120)*.
3. Glaessgen, E. H., & Stargel, D. S. (2012). *The Digital Twin Paradigm for Future NASA and U.S. Air Force Vehicles*. AIAA Paper 2012-1818.
4. Ansys Inc. — *Ansys Twin Builder Reduced-Order Modeling Documentation*.
5. Siemens Digital Industries Software — *Simcenter 3D & Simcenter Reduced Order Modeling*.
6. Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). *Isolation Forest*. IEEE ICDM.
