# Material Science Study & Material Selection Justification

## 1. Lightweight Satellite Panel Structural Context
Satellite structural panels (such as equipment decks, bus side walls, and payload mounting plates) must withstand launch vibrations, quasi-static acceleration loads, and orbital thermal cycling while minimizing structural mass. Using a **sandwich panel architecture** achieves high flexural rigidity per unit mass:
- **Top & Bottom Face Sheets:** Carry primary in-plane tensile/compressive bending stresses and provide flat mounting surfaces.
- **Honeycomb Core:** Separates the two face sheets to increase the second moment of area ($I$) and resists out-of-plane shear and flatwise compression at a fraction of solid metal density.

---

## 2. Candidate Face-Sheet Material Comparison

All solid alloy values below are documented from typical standard engineering references (MatWeb / ASM Aerospace Specification Metals / Aluminum Association standard typical values):

| Property | Units | Aluminium 6061-T6 (Selected) | Aluminium 5052-H32 (Candidate) | Engineering Significance |
|---|---|---|---|---|
| **Density ($\rho$)** | $\text{kg/m}^3$ ($\text{g/cm}^3$) | `2700` (`2.70`) | `2680` (`2.68`) | Determines structural mass; both are low-density light alloys |
| **Young's Modulus ($E$)** | $\text{GPa}$ | `68.9` | `70.3` | Governs elastic stiffness and deflection resistance |
| **Poisson's Ratio ($\nu$)** | dimensionless | `0.33` | `0.33` | Lateral strain coupling under axial loading |
| **Tensile Yield Strength ($\sigma_y$)** | $\text{MPa}$ | `276` | `193` | Stress limit before permanent plastic deformation |
| **Coefficient of Thermal Expansion ($\alpha$)** | $\mu\text{m}/(\text{m}\cdot^\circ\text{C})$ ($10^{-6}/^\circ\text{C}$) | `23.6` (20–100 °C) | `23.8` (20–100 °C) | Controls thermal strain ($\Delta L = \alpha L \Delta T$) during orbital heating/cooling |
| **Thermal Conductivity ($k$)** | $\text{W}/(\text{m}\cdot\text{K})$ | `167` | `138` | Heat dissipation capability across satellite electronics panels |

---

## 3. Honeycomb Core Material (Distinct from Solid Alloy)
Solid aluminium alloy properties **must not** be substituted directly for honeycomb core properties because a honeycomb core is a cellular, anisotropic structure (~97% open air/void volume in `1/8-5052-0.001` grade).

- **Core Alloy:** Strain-hardened **Aluminium 5052-H39** foil (reference: Hexcel HexWeb® TSB 120, designation `1/8-5052-0.001`: 1/8 in cell size, 0.001 in foil gauge).
- **Effective Core Density ($\rho_{\text{core}}$):** `72.1 kg/m³` (`4.5 pcf`) — ~2.7% of solid 5052 alloy density (`2680 kg/m³`).
- **Out-of-Plane Compressive Modulus ($E_c$, typical):** `1034 MPa` (`150 ksi`, `~1.034 GPa`).
- **Stabilized Compressive Strength (typical):** `3.93 MPa` (`570 psi`).
- **Plate Shear Modulus — L-Direction (typical):** `483 MPa` (`70 ksi`); **W-Direction (typical):** `214 MPa` (`31 ksi`).
- **Effective Core Thermal Properties (Explicitly Labeled Demonstration Assumptions):**
  - Effective transverse thermal conductivity is substantially lower than solid 5052 (`138 W/(m·K)`) due to minimal foil cross-sectional area (~2.7% solid fraction); for simplified educational modeling, an effective out-of-plane conductivity estimate of `~4.0 W/(m·K)` is used and explicitly labeled as an **effective demonstration estimate**, not a certified datasheet test value.
  - Effective in-plane CTE follows the base 5052 foil (`~23.8 × 10⁻⁶ /°C`) when unconstrained, though effective panel expansion is governed by the thicker bonded 6061-T6 face sheets.

---

## 4. Justification for Selecting Aluminium 6061-T6 Face Sheets + 5052 Honeycomb Core
1. **Higher Yield Strength (+43%):** Al 6061-T6 offers `276 MPa` yield strength compared to `193 MPa` for Al 5052-H32, providing a significantly larger elastic safety margin under bending and fastener/insert loads at virtually identical density (`2700` vs `2680 kg/m³`).
2. **Superior Thermal Conductivity (+21%):** `167 W/(m·K)` vs `138 W/(m·K)` enables better lateral heat spreading from onboard satellite electronics to radiator faces.
3. **Comparable Thermal Expansion:** `23.6` vs `23.8 × 10⁻⁶ /°C` minimizes CTE mismatch stress between the 6061-T6 face sheets and the 5052 honeycomb core during thermal excursions.
4. **Aerospace Heritage & Machinability:** 6061-T6 is heat-treatable, widely available in thin aerospace sheet gauges, and standard in CubeSat/small-satellite structural frames, paired with 5052-H39 honeycomb foil which has superior foil formability and corrosion resistance during core expansion.

---

## 5. Sandwich Panel Mass Comparison (300 mm × 200 mm × 15 mm Envelope)
- **Sandwich Panel (2 × 1.0 mm 6061-T6 face sheets + 13.0 mm 5052 honeycomb core at 72.1 kg/m³):**
  - Face sheet volume = $2 \times (0.300 \times 0.200 \times 0.001) = 1.20 \times 10^{-4}\text{ m}^3 \Rightarrow 0.3240\text{ kg}$
  - Core envelope volume = $0.300 \times 0.200 \times 0.013 = 7.80 \times 10^{-4}\text{ m}^3 \Rightarrow 0.0562\text{ kg}$
  - **Total Sandwich Mass (excluding adhesive):** `0.3802 kg` (`380.2 g`)
- **Equivalent-Thickness Solid 6061-T6 Plate (300 × 200 × 15 mm):**
  - Volume = $9.00 \times 10^{-4}\text{ m}^3 \Rightarrow 2.430\text{ kg}$ (`2430 g`)
- **Mass Savings:** **~84.4% mass reduction** (`2.05 kg` saved per panel) while retaining a `15 mm` structural thickness.

---

## 6. Documented References
1. ASM Aerospace Specification Metals / MatWeb — *Aluminum 6061-T6; 6061-T651*: https://asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA6061T6
2. ASM Aerospace Specification Metals / MatWeb — *Aluminum 5052-H32*: https://asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA5052H32
3. Hexcel Corporation — *HexWeb® Honeycomb Attributes and Properties (TSB 120)*: https://www.hexcel.com/user_area/content_media/raw/Honeycomb_Attributes_and_Properties.pdf
