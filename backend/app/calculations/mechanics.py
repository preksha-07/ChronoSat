"""
Transparent Material Behaviour & Simplified Engineering Calculations (NumPy).

All formulas are explicitly documented with inputs, units, engineering assumptions,
missing-input guards, and clear disclaimers stating these are simplified educational
calculations rather than Finite Element Analysis (FEA).
"""

from typing import Any, Dict, List, Optional
import numpy as np

from ..config import (
    AL_5052_CORE_EFFECTIVE_DENSITY_KGM3,
    CORE_THICKNESS_MM,
    FACE_SHEET_THICKNESS_MM,
    PANEL_LENGTH_MM,
    PANEL_WIDTH_MM,
    REFERENCE_TEMP_C,
)
from ..materials.catalog import get_material_by_id


def compute_vibration_rms(samples_ms2: np.ndarray) -> float:
    """Compute Root Mean Square: RMS = sqrt(mean(x^2))."""
    if samples_ms2.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(np.square(samples_ms2, dtype=np.float64))))


def generate_vibration_waveform(
    rms_target_ms2: float,
    dominant_freq_hz: float = 42.0,
    num_samples: int = 128,
    duration_s: float = 0.25,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """
    Generate a synthetic sinusoidal + harmonic + Gaussian noise acceleration waveform x(t)
    whose RMS matches the physical vibration target, then compute RMS directly via sqrt(mean(x^2)).
    """
    if rng is None:
        rng = np.random.default_rng(42)
    t = np.linspace(0.0, duration_s, num_samples, endpoint=False)
    carrier = np.sin(2.0 * np.pi * dominant_freq_hz * t) + 0.25 * np.sin(
        2.0 * np.pi * (2.0 * dominant_freq_hz) * t + 0.4
    )
    denom = float(np.sqrt(np.mean(np.square(carrier))))
    if denom > 1e-12:
        carrier = carrier / denom
    noise = rng.normal(0.0, 0.06, size=num_samples)
    return rms_target_ms2 * (carrier + noise)


def calculate_material_behaviour(
    temperature_c: float,
    reference_temp_c: float = REFERENCE_TEMP_C,
    length_mm: float = PANEL_LENGTH_MM,
    width_mm: float = PANEL_WIDTH_MM,
    face_thickness_mm: float = FACE_SHEET_THICKNESS_MM,
    core_thickness_mm: float = CORE_THICKNESS_MM,
    applied_force_n: float = 1200.0,
    applied_area_m2: Optional[float] = None,
    vibration_amplitude_ms2: float = 1.1,
    vibration_freq_hz: float = 42.0,
    material_id: str = "al_6061_t6",
    waveform_samples: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """
    Compute transparent simplified material behaviour metrics for the sandwich panel.
    Clearly reports input assumptions and guards against invalid/missing parameters.
    """
    mat = get_material_by_id(material_id)
    props = mat["properties"]

    rho_face = float(props["density_kg_m3"]["value"])
    youngs_gpa = float(props["youngs_modulus_gpa"]["value"])
    yield_mpa = float(props["yield_strength_mpa"]["value"])
    cte_per_c = float(props["cte_um_m_c"]["value"]) * 1e-6

    length_m = length_mm / 1000.0
    width_m = width_mm / 1000.0
    face_t_m = face_thickness_mm / 1000.0
    core_t_m = core_thickness_mm / 1000.0
    total_t_m = 2.0 * face_t_m + core_t_m

    assumption_notes: List[str] = []

    # A. Thermal Expansion: ΔL = α * L * ΔT
    delta_t_c = temperature_c - reference_temp_c
    delta_l_m = cte_per_c * length_m * delta_t_c
    delta_l_mm = delta_l_m * 1000.0

    # B. Mass Calculation: Mass = Density * Volume
    vol_two_faces_m3 = 2.0 * (length_m * width_m * face_t_m)
    vol_core_env_m3 = length_m * width_m * core_t_m
    mass_faces_kg = rho_face * vol_two_faces_m3
    mass_core_kg = AL_5052_CORE_EFFECTIVE_DENSITY_KGM3 * vol_core_env_m3
    total_mass_kg = mass_faces_kg + mass_core_kg

    vol_solid_equiv_m3 = length_m * width_m * total_t_m
    mass_solid_equiv_kg = rho_face * vol_solid_equiv_m3
    mass_savings_pct = (1.0 - (total_mass_kg / mass_solid_equiv_kg)) * 100.0

    # C. Stress Calculation: Stress = Force / Area
    default_face_area_m2 = 2.0 * width_m * face_t_m
    if applied_area_m2 is not None and applied_area_m2 > 0:
        effective_area_m2 = float(applied_area_m2)
        area_source = "User-supplied cross-sectional / bearing area"
    else:
        effective_area_m2 = default_face_area_m2
        area_source = f"Two face sheets cross-sectional area (2 × {width_mm:.1f} mm × {face_thickness_mm:.2f} mm)"

    stress_pa = applied_force_n / effective_area_m2
    stress_mpa = stress_pa / 1e6
    safety_factor_nominal = (yield_mpa / stress_mpa) if stress_mpa > 1e-9 else None
    if stress_mpa > yield_mpa:
        assumption_notes.append(
            f"Nominal stress ({stress_mpa:.2f} MPa) exceeds alloy yield strength ({yield_mpa:.0f} MPa); "
            "linear-elastic strain approximation no longer holds past yield."
        )

    # D. Strain Calculation: Strain = ΔL / L (+ mechanical σ/E)
    thermal_strain = delta_l_m / length_m
    mechanical_strain = stress_pa / (youngs_gpa * 1e9)
    total_strain = thermal_strain + mechanical_strain
    thermal_strain_ue = thermal_strain * 1e6
    total_strain_ue = total_strain * 1e6

    # E. Vibration RMS: RMS = sqrt(mean(x^2))
    if waveform_samples is None:
        waveform_samples = generate_vibration_waveform(
            rms_target_ms2=vibration_amplitude_ms2,
            dominant_freq_hz=vibration_freq_hz,
        )
    vibration_rms_ms2 = compute_vibration_rms(waveform_samples)

    # Simplified combined out-of-plane/expansion displacement estimate (mm)
    dynamic_deflection_mm = 0.045 * vibration_rms_ms2 * (1.0 + max(0.0, delta_t_c) / 250.0)
    estimated_displacement_mm = abs(delta_l_mm) + dynamic_deflection_mm

    if abs(length_mm - PANEL_LENGTH_MM) > 0.1 or abs(width_mm - PANEL_WIDTH_MM) > 0.1:
        assumption_notes.append(
            "Custom dimensions update analytical mass, thermal expansion, and face-sheet area calculations; "
            "the 3D STL CAD mesh remains fixed at the 300 × 200 × 15 mm reference geometry."
        )

    return {
        "material_id": material_id,
        "material_name": mat["name"],
        "inputs": {
            "temperature_c": round(temperature_c, 3),
            "reference_temp_c": round(reference_temp_c, 3),
            "delta_t_c": round(delta_t_c, 3),
            "length_mm": round(length_mm, 3),
            "width_mm": round(width_mm, 3),
            "face_thickness_mm": round(face_thickness_mm, 3),
            "core_thickness_mm": round(core_thickness_mm, 3),
            "total_thickness_mm": round(2.0 * face_thickness_mm + core_thickness_mm, 3),
            "applied_force_n": round(applied_force_n, 3),
            "vibration_freq_hz": round(vibration_freq_hz, 2),
            "alpha_per_c": cte_per_c,
            "face_density_kg_m3": rho_face,
            "core_effective_density_kg_m3": AL_5052_CORE_EFFECTIVE_DENSITY_KGM3,
            "face_cross_section_area_m2": round(effective_area_m2, 8),
            "area_source": area_source,
        },
        "formulas": {
            "thermal_expansion": {
                "equation": "ΔL = α × L × ΔT",
                "output_mm": round(delta_l_mm, 6),
                "output_m": float(f"{delta_l_m:.8e}"),
                "unit": "mm",
                "assumption": "Unconstrained linear isotropic expansion of face-sheet alloy over uniform ΔT.",
                "interpretation": (
                    f"A ΔT of {delta_t_c:+.1f} °C produces {delta_l_mm:+.4f} mm length change along the {length_mm:.0f} mm axis."
                ),
            },
            "mass": {
                "equation": "Mass = Density × Volume (m_total = m_faces + m_core)",
                "face_sheets_mass_kg": round(mass_faces_kg, 5),
                "honeycomb_core_mass_kg": round(mass_core_kg, 5),
                "total_sandwich_mass_kg": round(total_mass_kg, 5),
                "solid_equivalent_mass_kg": round(mass_solid_equiv_kg, 5),
                "mass_savings_percent": round(mass_savings_pct, 2),
                "unit": "kg",
                "assumption": "Excludes film adhesive (~2–5% in aerospace layups); uses effective core bulk density 72.1 kg/m³.",
                "interpretation": (
                    f"Sandwich construction weighs {total_mass_kg:.4f} kg vs. {mass_solid_equiv_kg:.4f} kg for a solid "
                    f"{2.0 * face_thickness_mm + core_thickness_mm:.1f} mm plate ({mass_savings_pct:.1f}% mass savings)."
                ),
            },
            "stress": {
                "equation": "Stress (σ) = Force / Area",
                "output_mpa": round(stress_mpa, 4),
                "yield_strength_mpa": yield_mpa,
                "nominal_safety_factor": round(safety_factor_nominal, 2) if safety_factor_nominal else None,
                "unit": "MPa",
                "area_m2": round(effective_area_m2, 8),
                "area_source": area_source,
                "assumption": f"Uniform axial load carried across {area_source}; not a 3D FEA stress tensor.",
                "interpretation": (
                    f"Nominal stress is {stress_mpa:.3f} MPa across {effective_area_m2 * 1e6:.1f} mm² "
                    f"(vs. {yield_mpa:.0f} MPa alloy yield strength)."
                ),
            },
            "strain": {
                "equation": "Strain (ε) = ΔL / L (+ σ / E)",
                "thermal_strain_dimensionless": float(f"{thermal_strain:.8e}"),
                "thermal_strain_ue": round(thermal_strain_ue, 3),
                "mechanical_strain_ue": round(mechanical_strain * 1e6, 3),
                "total_strain_ue": round(total_strain_ue, 3),
                "unit": "µε (microstrain)",
                "assumption": "Small-strain 1D linear-elastic superposition (ε_total = ΔL_thermal/L + σ/E).",
                "interpretation": (
                    f"Thermal strain is {thermal_strain_ue:+.2f} µε; mechanical strain is {mechanical_strain * 1e6:+.2f} µε "
                    f"(total {total_strain_ue:+.2f} µε)."
                ),
            },
            "vibration_rms": {
                "equation": "RMS = √(mean(x²))",
                "output_ms2": round(vibration_rms_ms2, 4),
                "sample_count": int(waveform_samples.size),
                "dominant_freq_hz": round(vibration_freq_hz, 2),
                "waveform_preview_ms2": [round(float(v), 4) for v in waveform_samples[:48]],
                "unit": "m/s²",
                "assumption": f"Computed over {int(waveform_samples.size)} samples at {vibration_freq_hz:.1f} Hz primary harmonic + controlled noise.",
                "interpretation": (
                    f"Root-mean-square acceleration of {vibration_rms_ms2:.3f} m/s² characterizes overall vibration energy."
                ),
            },
        },
        "estimated_displacement_mm": round(estimated_displacement_mm, 5),
        "assumption_notes": assumption_notes,
        "disclaimer": (
            "Simplified 1D/analytical engineering models for investigation and education. "
            "Not a Finite Element Analysis (FEA) solver or certified aerospace qualification calculation."
        ),
    }
