"""Central configuration and engineering constants for the Satellite Panel Digital Twin."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "digital_twin.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

# Reference panel dimensions (matches cad/panel_dimensions.json)
PANEL_LENGTH_MM = 300.0
PANEL_WIDTH_MM = 200.0
FACE_SHEET_THICKNESS_MM = 1.0
CORE_THICKNESS_MM = 13.0
TOTAL_THICKNESS_MM = 15.0
REFERENCE_TEMP_C = 20.0

# Selected material constants (verified values from ASM/MatWeb & Hexcel TSB 120)
AL_6061_T6_DENSITY_KGM3 = 2700.0
AL_6061_T6_YOUNGS_MODULUS_GPA = 68.9
AL_6061_T6_POISSON_RATIO = 0.33
AL_6061_T6_YIELD_STRENGTH_MPA = 276.0
AL_6061_T6_CTE_PER_C = 23.6e-6
AL_6061_T6_THERMAL_COND_WMK = 167.0

AL_5052_CORE_EFFECTIVE_DENSITY_KGM3 = 72.1  # Hexcel 1/8-5052-0.001 (4.5 pcf)
AL_5052_CORE_COMPRESSIVE_MODULUS_MPA = 1034.0  # 150 ksi typical

# Default demonstration monitoring thresholds (NOT certified aerospace safety limits)
DEFAULT_THRESHOLDS = {
    "temp_warning_high_c": 65.0,
    "temp_abnormal_high_c": 90.0,
    "temp_warning_low_c": -20.0,
    "temp_abnormal_low_c": -40.0,
    "vibration_warning_ms2": 4.5,
    "vibration_abnormal_ms2": 8.5,
    "displacement_warning_mm": 0.45,
    "displacement_abnormal_mm": 0.85,
}

VALID_SCENARIOS = (
    "normal",
    "high_temperature",
    "high_vibration",
    "abnormal_damage",
)
