"""
Generate ChronoSat Academic Project Poster Content (Markdown + Printable High-Res PNG Layout).
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.image as mpimg

ROOT = Path(__file__).resolve().parent.parent.parent
DOCS = ROOT / "docs"
DIAGRAMS = DOCS / "diagrams"
OUT_PNG = DIAGRAMS / "academic_poster.png"
OUT_MD = DOCS / "06_academic_poster.md"


def generate_poster_png():
    obs_path = DIAGRAMS / "observed_test_results.json"
    obs = json.loads(obs_path.read_text(encoding="utf-8")) if obs_path.exists() else {}
    summary = obs.get("scenario_summary", [])

    fig = plt.figure(figsize=(16, 11), dpi=180, facecolor="#f8fafc")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis("off")

    hdr = patches.FancyBboxPatch((0.25, 9.55), 15.5, 1.2, boxstyle="round,pad=0.05", facecolor="#0f172a", edgecolor="none")
    ax.add_patch(hdr)
    ax.text(8.0, 10.35, "ChronoSat: Digital Twin for Material Behaviour & Structural Health Monitoring of a Satellite Panel",
            ha="center", va="center", fontsize=17.5, fontweight="bold", color="#ffffff")
    ax.text(8.0, 9.82, "Al 6061-T6 Face Sheets + Al 5052 Honeycomb Core (300×200×15 mm)  |  Experiment Workbench + Fusion 360 CAD + FastAPI + Three.js + Isolation Forest",
            ha="center", va="center", fontsize=10.5, color="#93c5fd")

    def panel(x, y, w, h, title, body_lines, ec="#2563eb"):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", facecolor="#ffffff", edgecolor=ec, linewidth=1.6)
        ax.add_patch(box)
        ax.text(x + 0.18, y + h - 0.25, title, fontsize=11.5, fontweight="bold", color="#0f172a", va="top")
        ax.text(x + 0.18, y + h - 0.58, "\n".join(body_lines), fontsize=8.8, color="#334155", va="top", linespacing=1.38)

    panel(0.3, 6.7, 4.9, 2.6, "1. Purpose & Contribution", [
        "• Integrated engineering tool uniting material",
        "  selection, 3D CAD, manual experiments, scenarios,",
        "  1D mechanics, rules, and Isolation Forest.",
        "• Mode A allows manual thermal/mechanical trials;",
        "  Mode B steps through repeatable scenarios.",
        "• Educational & concept-evaluation scope",
        "  (non-FEA, non-flight-certified).",
    ])

    panel(0.3, 3.6, 4.9, 2.9, "2. Material Selection & Geometry", [
        "• Face Sheets (2×1 mm): Al 6061-T6 (+43% yield",
        "  276 vs 193 MPa; +21% k 167 vs 138 W/m·K).",
        "• Core (13 mm): Al 5052-H39 Honeycomb",
        "  (Hexcel 1/8-5052-0.001, ρ_eff = 72.1 kg/m³).",
        "• Representative 300×200×15 mm rectangular panel:",
        "  0.3802 kg vs. 2.430 kg solid → ~84.4% savings.",
    ])

    panel(0.3, 0.35, 4.9, 3.05, "3. Engineering Formulas & 9 Modules", [
        "• Thermal Expansion: ΔL = α × L × ΔT",
        "• Mass: m = ρ_face·V_faces + ρ_core·V_core",
        "• Nominal Stress: σ = F / A_faces",
        "• Strain: ε = ΔL / L + σ / E",
        "• Vibration RMS: RMS = √(mean(x²))",
        "• 9 Modules: Dashboard, Materials, CAD, Workbench,",
        "  Behaviour, Digital Twin, Health/ML, Analytics, Alerts.",
    ])

    box_arch = patches.FancyBboxPatch((5.45, 5.15), 5.1, 4.15, boxstyle="round,pad=0.06", facecolor="#ffffff", edgecolor="#2563eb", linewidth=1.6)
    ax.add_patch(box_arch)
    ax.text(5.63, 9.08, "4. System Architecture", fontsize=11.5, fontweight="bold", color="#0f172a", va="top")
    if (DIAGRAMS / "system_architecture.png").exists():
        img = mpimg.imread(str(DIAGRAMS / "system_architecture.png"))
        ax_img = fig.add_axes([0.348, 0.48, 0.305, 0.33])
        ax_img.imshow(img)
        ax_img.axis("off")

    box_mat = patches.FancyBboxPatch((5.45, 0.35), 5.1, 4.6, boxstyle="round,pad=0.06", facecolor="#ffffff", edgecolor="#15803d", linewidth=1.6)
    ax.add_patch(box_mat)
    ax.text(5.63, 4.73, "5. Material & Mass Efficiency Results", fontsize=11.5, fontweight="bold", color="#0f172a", va="top")
    if (DIAGRAMS / "material_and_scenario_summary.png").exists():
        img2 = mpimg.imread(str(DIAGRAMS / "material_and_scenario_summary.png"))
        ax_img2 = fig.add_axes([0.348, 0.055, 0.305, 0.34])
        ax_img2.imshow(img2)
        ax_img2.axis("off")

    box_res = patches.FancyBboxPatch((10.8, 4.85), 4.9, 4.45, boxstyle="round,pad=0.06", facecolor="#ffffff", edgecolor="#b45309", linewidth=1.6)
    ax.add_patch(box_res)
    ax.text(10.98, 9.08, "6. Multi-Scenario Telemetry Results", fontsize=11.5, fontweight="bold", color="#0f172a", va="top")
    if (DIAGRAMS / "scenario_simulation_results.png").exists():
        img3 = mpimg.imread(str(DIAGRAMS / "scenario_simulation_results.png"))
        ax_img3 = fig.add_axes([0.682, 0.46, 0.295, 0.35])
        ax_img3.imshow(img3)
        ax_img3.axis("off")

    summary_lines = [
        "• Compares Manual Experiments vs. Scenarios.",
        "• Explainable Rules vs. Isolation Forest Z-scores.",
    ]
    for s in summary:
        summary_lines.append(f"• {s['scenario']}: {s['avg_temp_c']}°C, {s['avg_vib_ms2']} m/s², {s['anomalies']} ML flags")
    summary_lines.extend([
        "• Applications: Aerospace/Material education,",
        "  concept studies; future physical DAQ integration.",
        "• Verified via Pytest suite & Vite TS build.",
    ])
    panel(10.8, 0.35, 4.9, 4.3, "7. Validation & Practical Relevance", summary_lines, ec="#7c3aed")

    fig.savefig(OUT_PNG, dpi=180)
    plt.close(fig)
    print(f"Saved ChronoSat Poster PNG -> {OUT_PNG}")


def generate_poster_md():
    OUT_MD.write_text(
        """# ChronoSat Academic Project Poster

Rendered poster layout image: `docs/diagrams/academic_poster.png`.

Includes: ChronoSat Title Banner, Purpose & Contribution, Material Selection & Rectangular Geometry Rationale, Engineering Formulas & 9 Modules, System Architecture, Material & Mass Results, Multi-Scenario Telemetry Results, and Practical Applications.
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    generate_poster_png()
    generate_poster_md()
