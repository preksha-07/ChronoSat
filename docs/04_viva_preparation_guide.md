# ChronoSat Viva Preparation Guide (Q&A)
**Project:** ChronoSat — Development of a Digital Twin Software for Material Behaviour Analysis and Structural Health Monitoring of a Lightweight Satellite Panel

---

## 1. Project Identity, Purpose & Novelty Questions

**Q1. What is ChronoSat in simple terms?**
ChronoSat is an integrated engineering software prototype for studying a `300 × 200 × 15 mm` aluminium honeycomb satellite structural panel. It brings together Material Science alloy selection, a 3-component 3D CAD model, an Experiment Workbench (supporting both manual user-configured experiments and repeatable reference scenarios), simplified 1D analytical formulas, rule-based monitoring, and Scikit-learn Isolation Forest anomaly detection across 9 web modules backed by SQLite.

**Q2. Why did you build ChronoSat? Does it connect to a real satellite?**
No—ChronoSat is an educational and early-stage concept-evaluation software tool, not a flight-certified system and not connected to physical sensors. We built it so students and engineers can interactively explore how material properties, thermal/mechanical loads, simulated sensor measurements, and monitoring algorithms work together without needing expensive vacuum chambers or shaker tables.

**Q3. What is novel about ChronoSat compared to existing systems?**
We do **not** claim to invent digital twins, honeycomb panels, or Isolation Forest. Established systems include NASA's Digital Twin / IVHM framework (Glaessgen & Stargel, AIAA 2012-1818), industrial Reduced-Order Modeling suites like **Ansys Twin Builder** and **Siemens Simcenter 3D**, and physical Lamb-wave/PZT honeycomb SHM research. ChronoSat's contribution is **integrating** alloy selection, 3-part CAD inspection, manual experiment configuration, repeatable scenarios, transparent 1D mechanics, rule-based thresholds, and Isolation Forest anomaly detection into one accessible, zero-hardware educational workflow.

---

## 2. Material Science & Rectangular Geometry Questions

**Q4. Why did you use a 300 × 200 × 15 mm rectangular sandwich panel?**
A flat rectangular panel (`2 × 1.0 mm` skins + `13.0 mm` core) represents a standard small-satellite equipment deck or CubeSat-class structural panel. Not all satellite panels are rectangular (cylindrical adapters and octagonal decks also exist), but rectangular geometry keeps analytical thermal expansion ($\Delta L = \alpha L \Delta T$) and axial area ($A = 2 W t_f$) transparent and verifiable for second-year study.

**Q5. Why do satellites use honeycomb sandwich panels instead of solid plates?**
A solid 15 mm Aluminium 6061-T6 plate (`300 × 200 mm`) weighs `2.430 kg`. Replacing the middle 13 mm with an Aluminium 5052 honeycomb core (`72.1 kg/m³`) between two 1 mm 6061-T6 face sheets reduces mass to `0.3802 kg` (excluding adhesive)—an **84.4% mass reduction**—while separating the stiff skins to preserve high bending stiffness.

**Q6. Why did you select Aluminium 6061-T6 for face sheets over Aluminium 5052-H32?**
Both have nearly identical density (`2700` vs `2680 kg/m³`) and CTE (`23.6` vs `23.8 µm/(m·°C)`). While 5052-H32 has slightly higher solid modulus (`70.3` vs `68.9 GPa`) and better deep-drawing formability, flat sandwich skins do not need deep drawing—they need yield margin and heat spreading. **Al 6061-T6** provides **+43% higher yield strength** (`276` vs `193 MPa`) and **+21% higher thermal conductivity** (`167` vs `138 W/(m·K)`). Meanwhile, **Al 5052-H39** is retained for the honeycomb core foil because of its foil formability and corrosion resistance.

**Q7. Why are solid aluminium properties NOT used for the honeycomb core?**
A honeycomb core (`1/8-5052-0.001`) is ~97.3% void volume with an effective bulk density of `72.1 kg/m³` and **anisotropic/orthotropic** mechanical properties (`1034 MPa` out-of-plane compressive modulus; `483 MPa` L-direction and `214 MPa` W-direction plate shear moduli). Its out-of-plane thermal conductivity (`~4.0 W/(m·K)`) is a simplified demonstration estimate, explicitly distinguished from verified datasheet values.

---

## 3. CAD, Calculations & Experiment Workbench Questions

**Q8. How does CAD integration work, and why is the 3D cell pitch 16 mm?**
`cad/fusion360_honeycomb_panel.py` contains the Autodesk Fusion 360 Python API script to build all 3 components and export `.step` and `.stl`. Because Fusion 360 desktop is separate and browsers cannot directly render `.step` in Three.js, `cad/generate_panel_meshes.py` independently generated matching binary `.stl` meshes (`15,840` triangles total) in `frontend/public/models/`. We macro-scaled visual cells to `16 mm` for crisp browser rendering while all engineering calculations use the verified `72.1 kg/m³` density of `1/8-5052-0.001`.

**Q9. Walk through the five material behaviour formulas.**
1. **Thermal Expansion:** $\Delta L = \alpha \times L \times \Delta T$ (at `80 °C` vs `20 °C`, $\Delta L = 23.6\times10^{-6} \times 300 \times 60 = 0.4248\text{ mm}$).
2. **Mass:** $m = \rho_{\text{faces}} V_{\text{faces}} + \rho_{\text{core,eff}} V_{\text{core}} = 0.3240 + 0.0562 = 0.3802\text{ kg}$.
3. **Nominal Stress:** $\sigma = F / A_{\text{faces}}$ (at `500 N` across `400 mm²`, $\sigma = 1.25\text{ MPa}$).
4. **Strain:** $\varepsilon = \Delta L / L + \sigma / E$ (thermal + 1D mechanical strain in $\mu\varepsilon$).
5. **Vibration RMS:** $\text{RMS} = \sqrt{\text{mean}(x^2)}$, computed via NumPy over a synthesized waveform $x(t)$.

**Q10. How does Mode A (Manual Experiment) differ from Mode B (Scenario Simulation)?**
- **Mode A** lets the user configure operating conditions (temperatures, force, area, vibration, dimensions) separately from simulated sensor measurements, apply them step-by-step, run ML on demand, and save experiments to SQLite without scenario defaults overwriting inputs.
- **Mode B** provides four repeatable scenarios (`normal`, `high_temperature`, `high_vibration`, `abnormal_damage`) with **Step Forward** deltas for live comparisons in Analytics.

**Q11. Does ChronoSat perform Finite Element Analysis (FEA)?**
No. All math uses simplified 1D analytical equations, and the 3D Digital Twin clearly labels deformation as **visual exaggeration** while showing exact numerical displacement separately.

---

## 4. Monitoring, Isolation Forest & Architecture Questions

**Q12. How does Rule-Based Monitoring differ from Isolation Forest, and why can they disagree?**
- **Rule-Based Monitoring** checks individual measurements (`temperature_c`, `vibration_rms_ms2`, `displacement_mm`) against configurable demonstration limits (`Healthy`, `Warning`, `Abnormal`).
- **Isolation Forest** (`Scikit-learn` `StandardScaler` + `IsolationForest` trained on `600` normal baseline samples across 5 features) scores multi-variable combinations.
- They can disagree when a combination of measurements is unusual (e.g., high displacement at low temperature) even if individual thresholds are not yet breached, or vice versa. An Isolation Forest **Anomaly** is a statistical outlier—**not** a probability of failure or confirmed physical crack.

**Q13. What are ChronoSat's main limitations?**
1. Software-only prototype with simulated/user-entered measurements (no hardware DAQ).
2. Simplified 1D analytical formulas instead of 3D FEA.
3. Configurable demonstration limits are not certified spacecraft limits.
4. Isolation Forest flags statistical patterns, not physical damage.
