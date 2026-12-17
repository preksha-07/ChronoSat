"""Unit tests for transparent material behaviour calculations."""

import numpy as np
from app.calculations.mechanics import (
    calculate_material_behaviour,
    compute_vibration_rms,
)


def test_thermal_expansion_and_strain():
    res = calculate_material_behaviour(
        temperature_c=70.0,
        reference_temp_c=20.0,
        length_mm=300.0,
        width_mm=200.0,
        face_thickness_mm=1.0,
        core_thickness_mm=13.0,
        applied_force_n=1200.0,
        vibration_amplitude_ms2=1.0,
        material_id="al_6061_t6",
    )
    # ΔL = 23.6e-6 * 300 * 50 = 0.354 mm
    assert abs(res["formulas"]["thermal_expansion"]["output_mm"] - 0.354) < 1e-4
    # Thermal strain = 23.6e-6 * 50 = 1180 ue
    assert abs(res["formulas"]["strain"]["thermal_strain_ue"] - 1180.0) < 0.5


def test_sandwich_panel_mass_and_savings():
    res = calculate_material_behaviour(temperature_c=20.0, material_id="al_6061_t6")
    mass = res["formulas"]["mass"]
    # Face sheets: 2 * 0.3 * 0.2 * 0.001 * 2700 = 0.324 kg
    assert abs(mass["face_sheets_mass_kg"] - 0.324) < 1e-4
    # Core: 0.3 * 0.2 * 0.013 * 72.1 = 0.056238 kg
    assert abs(mass["honeycomb_core_mass_kg"] - 0.05624) < 1e-4
    assert abs(mass["total_sandwich_mass_kg"] - 0.38024) < 1e-4
    assert mass["mass_savings_percent"] > 84.0


def test_stress_calculation():
    res = calculate_material_behaviour(
        temperature_c=20.0,
        width_mm=200.0,
        face_thickness_mm=1.0,
        applied_force_n=1200.0,
    )
    # Area = 2 * 0.2 * 0.001 = 4e-4 m^2 -> Stress = 1200 / 4e-4 = 3.0 MPa
    assert abs(res["formulas"]["stress"]["output_mpa"] - 3.0) < 1e-4


def test_vibration_rms_exactness():
    samples = np.array([3.0, -3.0, 3.0, -3.0], dtype=np.float64)
    assert abs(compute_vibration_rms(samples) - 3.0) < 1e-9
