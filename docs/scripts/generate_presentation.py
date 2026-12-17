"""
Generate ChronoSat Academic Evaluation PowerPoint Presentation (.pptx)
using python-pptx and actual generated project diagrams & observed test metrics.
"""

import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent.parent
DOCS = ROOT / "docs"
DIAGRAMS = DOCS / "diagrams"
OUT_PPTX = DOCS / "Satellite_Panel_Digital_Twin_Presentation.pptx"

NAVY = RGBColor(15, 23, 42)
BLUE = RGBColor(37, 99, 235)
SLATE = RGBColor(51, 65, 85)
MUTED = RGBColor(100, 116, 139)
WHITE = RGBColor(255, 255, 255)


def add_header_slide(prs, title: str, subtitle: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    accent = slide.shapes.add_shape(1, Inches(0.8), Inches(1.25), Inches(1.6), Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.5), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = "\n" + subtitle
    p2.font.size = Pt(18)
    p2.font.color.rgb = RGBColor(148, 163, 184)

    footer = slide.shapes.add_textbox(Inches(0.8), Inches(6.2), Inches(11.5), Inches(0.8))
    fp = footer.text_frame.paragraphs[0]
    fp.text = "ChronoSat | 2nd-Year CS & Material Science Interdisciplinary Engineering Project"
    fp.font.size = Pt(13)
    fp.font.color.rgb = RGBColor(148, 163, 184)


def add_bullet_slide(prs, title: str, bullets: list, image_path: Path | None = None, caption: str = ""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    ttb = slide.shapes.add_textbox(Inches(0.6), Inches(0.2), Inches(12.0), Inches(0.6))
    tp = ttb.text_frame.paragraphs[0]
    tp.text = title
    tp.font.size = Pt(23)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    width_in = 6.2 if image_path else 11.9
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(1.25), Inches(width_in), Inches(5.8))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {b}"
        p.font.size = Pt(15.5 if not image_path else 14.2)
        p.font.color.rgb = SLATE
        p.space_after = Pt(10)

    if image_path and image_path.exists():
        slide.shapes.add_picture(str(image_path), Inches(7.05), Inches(1.3), width=Inches(5.75))
        if caption:
            cap_tb = slide.shapes.add_textbox(Inches(7.05), Inches(6.55), Inches(5.75), Inches(0.5))
            cp = cap_tb.text_frame.paragraphs[0]
            cp.text = caption
            cp.font.size = Pt(11)
            cp.font.color.rgb = MUTED
            cp.alignment = PP_ALIGN.CENTER


def add_image_focus_slide(prs, title: str, image_path: Path, note: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    ttb = slide.shapes.add_textbox(Inches(0.6), Inches(0.2), Inches(12.0), Inches(0.6))
    tp = ttb.text_frame.paragraphs[0]
    tp.text = title
    tp.font.size = Pt(23)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    if image_path.exists():
        slide.shapes.add_picture(str(image_path), Inches(0.8), Inches(1.15), height=Inches(5.55))

    ntb = slide.shapes.add_textbox(Inches(0.6), Inches(6.8), Inches(12.1), Inches(0.5))
    np_ = ntb.text_frame.paragraphs[0]
    np_.text = note
    np_.font.size = Pt(12.5)
    np_.font.color.rgb = MUTED


def main():
    obs_path = DIAGRAMS / "observed_test_results.json"
    obs = json.loads(obs_path.read_text(encoding="utf-8")) if obs_path.exists() else {}
    summary = obs.get("scenario_summary", [])

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    add_header_slide(
        prs,
        "ChronoSat",
        "Development of a Digital Twin Software for Material Behaviour Analysis and Structural Health Monitoring of a Lightweight Satellite Panel",
    )

    add_bullet_slide(prs, "1. Purpose of ChronoSat & Problem Statement", [
        "Spacecraft panels endure launch vibration and orbital thermal cycles while strict launch mass budgets forbid heavy solid metal plates.",
        "ChronoSat unifies material selection, 3D honeycomb sandwich CAD, user-configurable manual experiments, simplified 1D mechanics, rule-based monitoring, and Isolation Forest anomaly detection.",
        "Enables students and engineers to investigate how thermal/mechanical conditions influence structural behaviour and anomaly indicators.",
        "Educational & early-stage concept-evaluation tool — not a certified flight monitoring system or FEA replacement.",
    ])

    add_bullet_slide(
        prs,
        "2. Material Science Selection & Trade-Offs",
        [
            "Selected Face Sheets: Aluminium 6061-T6 (ρ = 2700 kg/m³, E = 68.9 GPa, Yield = 276 MPa, k = 167 W/(m·K), α = 23.6 µm/m·°C).",
            "Evaluated Alternative: Aluminium 5052-H32 (193 MPa yield, 138 W/(m·K)) — rejected for skins due to 30% lower yield strength and 17% lower thermal conductivity.",
            "Selected Core: Al 5052-H39 Honeycomb (1/8-5052-0.001, ~97.3% void volume, effective density 72.1 kg/m³, orthotropic moduli).",
            "Mass Efficiency: 0.3802 kg sandwich panel vs. 2.430 kg solid 15 mm plate → ~84.4% mass reduction.",
        ],
        DIAGRAMS / "material_and_scenario_summary.png",
        "ASM/MatWeb & Hexcel TSB 120 verified data comparison",
    )

    add_bullet_slide(prs, "3. Rectangular Panel Geometry (300 × 200 × 15 mm) & CAD", [
        "Representative flat spacecraft equipment-deck / CubeSat-class structural panel (not claiming all satellite panels are rectangular).",
        "Two 1.0 mm Al 6061-T6 skins carry axial/bending stresses; 13.0 mm Al 5052 core separates skins and carries transverse shear.",
        "Fusion 360 Python API script (`cad/fusion360_honeycomb_panel.py`) + Python binary STL generator (`cad/generate_panel_meshes.py`, 15,840 triangles).",
        "Interactive 3D viewer supports component selection (Top Sheet, Core, Bottom Sheet), labels, and assembled/exploded views.",
    ])

    add_bullet_slide(prs, "4. Novelty & Contribution: Existing Systems vs. ChronoSat", [
        "NASA Digital Twin / IVHM (Glaessgen & Stargel, AIAA 2012-1818): Foundational multiphysics fleet-history flight twin paradigm.",
        "Ansys Twin Builder & Siemens Simcenter 3D: Industrial FEA/CFD Reduced-Order Modeling (ROM) suites for launch qualification.",
        "NASA NTRS Honeycomb SHM Studies: Physical Lamb-wave / PZT sensor experiments for debonding detection.",
        "ChronoSat Contribution: Integrates alloy justification, 3-part CAD, manual experiment workbench, repeatable scenarios, transparent 1D math, rules, and Isolation Forest into one accessible 9-module workflow.",
    ])

    add_image_focus_slide(
        prs,
        "5. System Architecture & 9-Module Navigation",
        DIAGRAMS / "system_architecture.png",
        "React + TypeScript + R3F + Plotly | FastAPI + NumPy + Pandas + Scikit-learn | SQLite + SQLAlchemy | Fusion 360 Python API",
    )

    add_bullet_slide(prs, "6. Experiment Workbench (Mode A & Mode B)", [
        "Mode A (Manual Experiment Mode): Separates operating conditions (Temp, Force, Area, Vib Accel, Freq, Dimensions) from simulated sensor measurements.",
        "Users click Apply Experiment, Update Readings, Run ML Analysis, Save Experiment, or Reset/Clear without scenario defaults overwriting manual inputs.",
        "Mode B (Scenario Simulation Mode): Repeatable reference scenarios (Normal, High Temp, High Vib, Abnormal/Damage-like) with Start, Pause, Step Forward (showing deltas), and Reset.",
        "Saved manual experiments and predefined scenarios are compared side-by-side in Analytics.",
    ])

    add_bullet_slide(prs, "7. Explainable Monitoring: Rule-Based vs. Isolation Forest", [
        "Rule-Based Monitoring: Evaluates Temperature, Vibration RMS, and Displacement against configurable thresholds (Healthy / Warning / Abnormal).",
        "Isolation Forest (Scikit-learn): Unsupervised tree ensemble trained on 600 normal baseline samples across 5 standardized features.",
        "Why They Differ: Rules check single variables independently; Isolation Forest detects unusual multi-feature combinations.",
        "Honest Scope: An Isolation Forest anomaly is a statistical pattern outlier—NOT a probability of failure or confirmed physical crack.",
    ])

    scenario_bullets = [
        "Pytest unit & API integration suite + Vite TypeScript production build verified passing.",
        "Live multi-scenario comparison captured in SQLite:",
    ]
    for s in summary:
        scenario_bullets.append(
            f"{s['scenario']}: Avg Temp {s['avg_temp_c']} °C, Avg Vib {s['avg_vib_ms2']} m/s², Avg Disp {s['avg_disp_mm']} mm, ML Flags: {s['anomalies']}/{s['readings']}"
        )

    add_bullet_slide(
        prs,
        "8. Observed Results & Validation",
        scenario_bullets,
        DIAGRAMS / "scenario_simulation_results.png",
        "Observed telemetry across Normal, High Temp, High Vib, and Abnormal scenarios",
    )

    add_bullet_slide(prs, "9. Potential Applications & Conclusion", [
        "Current Supported Uses: Aerospace & Material Science education, lightweight sandwich panel trade-offs, digital twin workflow learning.",
        "Future Extensions (Requires Hardware & Validated Solvers): Benchtop DAQ streaming, reduced-order FEA fields, spacecraft bus panels.",
        "Conclusion: ChronoSat delivers a practical, transparent engineering workbench uniting Material Science, CAD, simulation, and ML monitoring.",
    ])

    prs.save(OUT_PPTX)
    print(f"Saved ChronoSat PowerPoint -> {OUT_PPTX}")


if __name__ == "__main__":
    main()
