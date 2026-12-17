"""
Verified Material Science Catalog for ChronoSat Satellite Honeycomb Sandwich Panel.

Distinguishes strictly between:
1. Solid Aluminium Alloy Face Sheets (Al 6061-T6 selected vs. Al 5052-H32 candidate)
2. Cellular Aluminium Honeycomb Core (Al 5052-H39 HexWeb 1/8-5052-0.001 effective properties)
3. Composite Sandwich Panel Assembly Behaviour & Rectangular Geometry Rationale
"""

from typing import Any, Dict, List


MATERIALS_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "al_6061_t6",
        "name": "Aluminium 6061-T6",
        "role": "Selected Face Sheet Alloy",
        "used_in": "Top & Bottom Face Sheets (1.0 mm each)",
        "selected": True,
        "category": "Solid Wrought Aluminium Alloy (Mg-Si, Precipitation Hardened)",
        "description": (
            "Heat-treated aluminium-magnesium-silicon alloy offering high yield strength, "
            "good thermal conductivity, corrosion resistance, and excellent machinability. "
            "Widely used in small-satellite structural frames and honeycomb panel face sheets."
        ),
        "advantages": [
            "High tensile yield strength (276 MPa) provides +43% higher elastic margin than 5052-H32.",
            "High thermal conductivity (167 W/(m·K)) spreads localized electronics heat efficiently.",
            "Good machinability and established heritage in CubeSat and small-satellite frames.",
        ],
        "limitations": [
            "Lower cold-formability than 5052 in tight bend radii or ultra-thin foil expansion.",
            "Slightly lower weldability efficiency without post-weld heat treatment (T6 temper softens in HAZ).",
        ],
        "selection_decision": (
            "SELECTED for Top & Bottom Face Sheets: Flat sandwich face sheets do not require complex deep "
            "drawing; they require high in-plane yield strength (276 MPa) and lateral thermal spreading (167 W/(m·K)) "
            "at low density (2700 kg/m³)."
        ),
        "properties": {
            "density_kg_m3": {"value": 2700.0, "unit": "kg/m³", "verified": True, "note": "2.70 g/cm³"},
            "youngs_modulus_gpa": {"value": 68.9, "unit": "GPa", "verified": True, "note": "Tensile modulus"},
            "poissons_ratio": {"value": 0.33, "unit": "-", "verified": True, "note": "Isotropic elastic"},
            "yield_strength_mpa": {"value": 276.0, "unit": "MPa", "verified": True, "note": "Tensile yield (0.2% offset)"},
            "cte_um_m_c": {"value": 23.6, "unit": "µm/(m·°C)", "verified": True, "note": "Average 20–100 °C"},
            "thermal_conductivity_w_mk": {"value": 167.0, "unit": "W/(m·K)", "verified": True, "note": "At 25 °C"},
        },
        "source": "ASM Aerospace Specification Metals / MatWeb (MA6061T6)",
        "source_url": "https://asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA6061T6",
    },
    {
        "id": "al_5052_h32",
        "name": "Aluminium 5052-H32",
        "role": "Alternative Candidate Face Sheet Alloy",
        "used_in": "Evaluated as Alternative Face Sheet (Not Selected for Skins)",
        "selected": False,
        "category": "Solid Wrought Aluminium Alloy (Mg, Strain-Hardened)",
        "description": (
            "Non-heat-treatable aluminium-magnesium alloy with high fatigue endurance, "
            "excellent formability, and marine/corrosion resistance. Lower yield strength "
            "and thermal conductivity than 6061-T6 for face-sheet structural bending loads."
        ),
        "advantages": [
            "Slightly lower density (2680 vs. 2700 kg/m³) and marginally higher modulus (70.3 vs. 68.9 GPa).",
            "Superior formability and corrosion resistance in sheet and foil forming.",
            "Good cyclic fatigue resistance without precipitation heat-treatment sensitivity.",
        ],
        "limitations": [
            "Substantially lower tensile yield strength (193 MPa vs. 276 MPa for 6061-T6).",
            "Lower thermal conductivity (138 W/(m·K) vs. 167 W/(m·K)), reducing heat-spreading capability.",
        ],
        "selection_decision": (
            "REJECTED as Face Sheet (retained as 5052-H39 alloy for the Honeycomb Core): For flat load-bearing "
            "skins, the 30% drop in yield strength (193 vs. 276 MPa) and 17% drop in thermal conductivity outweigh "
            "the tiny 0.7% density saving (2680 vs. 2700 kg/m³)."
        ),
        "properties": {
            "density_kg_m3": {"value": 2680.0, "unit": "kg/m³", "verified": True, "note": "2.68 g/cm³"},
            "youngs_modulus_gpa": {"value": 70.3, "unit": "GPa", "verified": True, "note": "Tensile modulus"},
            "poissons_ratio": {"value": 0.33, "unit": "-", "verified": True, "note": "Isotropic elastic"},
            "yield_strength_mpa": {"value": 193.0, "unit": "MPa", "verified": True, "note": "Tensile yield (0.2% offset)"},
            "cte_um_m_c": {"value": 23.8, "unit": "µm/(m·°C)", "verified": True, "note": "Average 20–100 °C"},
            "thermal_conductivity_w_mk": {"value": 138.0, "unit": "W/(m·K)", "verified": True, "note": "At 25 °C"},
        },
        "source": "ASM Aerospace Specification Metals / MatWeb (MA5052H32)",
        "source_url": "https://asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA5052H32",
    },
    {
        "id": "honeycomb_5052_core",
        "name": "Aluminium 5052-H39 Honeycomb Core (1/8-5052-0.001)",
        "role": "Selected Sandwich Core (Effective Cellular Properties)",
        "used_in": "Central Sandwich Core (13.0 mm height)",
        "selected": True,
        "category": "Hexagonal Cellular Core Structure (~97.3% Void Volume)",
        "description": (
            "Aerospace-grade hexagonal honeycomb expanded from strain-hardened 5052-H39 foil "
            "(1/8 in cell size, 0.001 in foil gauge). Mechanical properties are anisotropic and "
            "governed by cell geometry rather than solid metal bulk values."
        ),
        "advantages": [
            "Ultra-low effective bulk density (72.1 kg/m³ — ~97.3% void space), cutting sandwich mass by ~84.4% vs. solid plate.",
            "Separates face sheets by 13 mm to dramatically increase bending stiffness (second moment of area).",
            "Resists out-of-plane flatwise compression (3.93 MPa stabilized) and transverse shear loads.",
        ],
        "limitations": [
            "Strongly orthotropic: shear modulus differs between L (483 MPa) and W (214 MPa) directions.",
            "Very low out-of-plane thermal conductivity (~4 W/(m·K) estimate) due to tiny solid foil cross-section.",
            "Requires edge inserts or potting around localized bolted fasteners to prevent core crushing.",
        ],
        "selection_decision": (
            "SELECTED as Core: HexWeb 5052-H39 foil offers corrosion resistance, stable foil expansion, "
            "compatible CTE (~23.8 µm/(m·°C)) with 6061-T6 skins (23.6 µm/(m·°C)), and standard aerospace heritage."
        ),
        "properties": {
            "density_kg_m3": {"value": 72.1, "unit": "kg/m³", "verified": True, "note": "4.5 pcf nominal effective bulk density (Hexcel TSB 120)"},
            "compressive_modulus_mpa": {"value": 1034.0, "unit": "MPa", "verified": True, "note": "150 ksi out-of-plane stabilized typical (NOT isotropic E)"},
            "compressive_strength_mpa": {"value": 3.93, "unit": "MPa", "verified": True, "note": "570 psi stabilized flatwise compressive strength"},
            "shear_modulus_l_mpa": {"value": 483.0, "unit": "MPa", "verified": True, "note": "70 ksi L-direction (ribbon) plate shear modulus"},
            "shear_modulus_w_mpa": {"value": 214.0, "unit": "MPa", "verified": True, "note": "31 ksi W-direction (transverse) plate shear modulus"},
            "poissons_ratio": {"value": None, "unit": "-", "verified": False, "note": "Not a single isotropic constant; cellular core is strongly orthotropic"},
            "cte_um_m_c": {"value": 23.8, "unit": "µm/(m·°C)", "verified": False, "note": "Effective demonstration estimate based on 5052 foil; constrained by bonded 6061-T6 face sheets"},
            "thermal_conductivity_w_mk": {"value": 4.0, "unit": "W/(m·K)", "verified": False, "note": "Effective demonstration estimate (~2.7% solid foil fraction out-of-plane); NOT a certified datasheet test value"},
        },
        "source": "Hexcel HexWeb Honeycomb Attributes and Properties (TSB 120) + Demonstration Effective Thermal Estimates",
        "source_url": "https://www.hexcel.com/user_area/content_media/raw/Honeycomb_Attributes_and_Properties.pdf",
    },
]

PROPERTY_EXPLANATIONS: List[Dict[str, str]] = [
    {
        "property": "Density (ρ)",
        "unit": "kg/m³",
        "meaning": "Mass per unit volume. Directly governs panel mass (m = ρ·V) and launch mass budget.",
    },
    {
        "property": "Young's Modulus (E)",
        "unit": "GPa",
        "meaning": "Ratio of stress to elastic strain (stiffness). Higher E reduces elastic deflection under mechanical load.",
    },
    {
        "property": "Poisson's Ratio (ν)",
        "unit": "dimensionless",
        "meaning": "Ratio of transverse contraction strain to axial elongation strain under uniaxial loading.",
    },
    {
        "property": "Yield Strength (σ_y)",
        "unit": "MPa",
        "meaning": "Stress limit above which permanent plastic deformation begins; governs elastic structural safety margin.",
    },
    {
        "property": "Coefficient of Thermal Expansion (α / CTE)",
        "unit": "µm/(m·°C)",
        "meaning": "Fractional change in length per °C temperature rise (ΔL = α·L·ΔT) during sunlit/eclipse thermal excursions.",
    },
    {
        "property": "Thermal Conductivity (k)",
        "unit": "W/(m·K)",
        "meaning": "Rate of heat conduction through the sheet. Higher k helps spread electronics heat across the panel.",
    },
]

SELECTION_RATIONALE: Dict[str, Any] = {
    "selected_face_sheet": "Aluminium 6061-T6",
    "selected_core": "Aluminium 5052-H39 Honeycomb Core (1/8-5052-0.001)",
    "reasons": [
        {
            "criterion": "Strength-to-Weight Trade-Off",
            "detail": "Al 6061-T6 provides 276 MPa yield strength vs. 193 MPa for Al 5052-H32 (+43% yield margin) at virtually identical density (2700 vs. 2680 kg/m³).",
        },
        {
            "criterion": "Stiffness vs. Mass Distribution",
            "detail": "Al 5052-H32 has slightly higher solid modulus (70.3 vs. 68.9 GPa), but panel bending stiffness comes primarily from separating the two skins by the 13 mm honeycomb core.",
        },
        {
            "criterion": "Thermal Spreading & CTE Compatibility",
            "detail": "Al 6061-T6 conducts heat better (167 vs. 138 W/(m·K)), while its CTE (23.6 µm/(m·°C)) matches the 5052 core foil (23.8 µm/(m·°C)) to limit thermal mismatch.",
        },
        {
            "criterion": "Distinct Roles of Skins vs. Core",
            "detail": "Face sheets carry in-plane tension/compression and electronics mounting loads; the 72.1 kg/m³ honeycomb core carries transverse shear and keeps skins separated at ~84.4% mass savings vs. a solid plate.",
        },
    ],
    "important_distinction": (
        "Solid aluminium properties (E = 68.9–70.3 GPa, ρ ≈ 2700 kg/m³) apply only to the face sheets. "
        "The honeycomb core is ~97.3% void space and has an effective bulk density of 72.1 kg/m³ and orthotropic "
        "shear/compressive moduli rather than isotropic solid-metal properties."
    ),
}

GEOMETRY_RATIONALE: Dict[str, Any] = {
    "reference_dimensions": "300.0 mm (L) × 200.0 mm (W) × 15.0 mm (H)",
    "why_rectangular": [
        "A flat rectangular panel is a standard representative structural element for spacecraft equipment decks, avionics trays, and small-satellite side panels (3U/6U CubeSat-class envelope).",
        "Not all satellite panels are rectangular (cylindrical adapters, solar wings, and octagonal bus decks also exist); rectangular geometry keeps analytical thermal expansion (ΔL = α·L·ΔT) and area calculations transparent for second-year engineering study.",
        "Sandwich thickness (2 × 1.0 mm face sheets + 13.0 mm core) creates high bending stiffness while saving ~84.4% mass compared to a 15 mm solid 6061-T6 plate.",
    ],
}


def get_material_by_id(material_id: str) -> Dict[str, Any]:
    for mat in MATERIALS_CATALOG:
        if mat["id"] == material_id:
            return mat
    raise ValueError(f"Unknown material_id: {material_id}")
