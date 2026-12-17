"""
Generate high-resolution academic diagrams for the Project Report, PowerPoint, and Poster:
  1. docs/diagrams/methodology_flowchart.png
  2. docs/diagrams/system_architecture.png
  3. docs/diagrams/data_flow_diagram.png
  4. docs/diagrams/material_and_scenario_summary.png
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches


OUT_DIR = Path(__file__).resolve().parent.parent / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _draw_box(ax, x, y, w, h, text, fc="#eff6ff", ec="#2563eb", tc="#0f172a", fs=9.5, bold=False):
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.02",
        facecolor=fc, edgecolor=ec, linewidth=1.6,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs,
        fontweight="bold" if bold else "normal",
        color=tc, family="DejaVu Sans",
    )


def _arrow(ax, x1, y1, x2, y2, color="#334155"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=2, shrinkB=2),
    )


def generate_methodology_flowchart():
    fig, ax = plt.subplots(figsize=(11, 13), dpi=180)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 16)
    ax.axis("off")

    ax.text(
        5, 15.5,
        "15-Step Project Methodology Flowchart",
        ha="center", va="center", fontsize=15, fontweight="bold", color="#0f172a"
    )

    steps = [
        ("1. Study Lightweight Satellite Panel Problem", "#e0f2fe", "#0284c7"),
        ("2. Research & Compare Alloys (Al 6061-T6 vs Al 5052-H32)", "#e0f2fe", "#0284c7"),
        ("3. Select 6061-T6 Face Sheets & 5052 Honeycomb Core", "#e0f2fe", "#0284c7"),
        ("4. Design 3-Component Sandwich Panel (Fusion 360 API + STL)", "#dcfce7", "#15803d"),
        ("5. Implement & Validate Material Behaviour Formulas (NumPy)", "#dcfce7", "#15803d"),
        ("6. Build Reproducible Sensor Simulation (4 Scenarios)", "#fef3c7", "#b45309"),
        ("7. Develop FastAPI Backend & SQLite / SQLAlchemy DB", "#fef3c7", "#b45309"),
        ("8. Build React + TypeScript 9-Module ChronoSat UI", "#ede9fe", "#6d28d9"),
        ("9. Integrate STL Meshes into Three.js / R3F 3D Viewer", "#ede9fe", "#6d28d9"),
        ("10. Synchronize Digital Twin with Live Backend Telemetry", "#ede9fe", "#6d28d9"),
        ("11. Implement Rule-Based Health Monitoring (3 States)", "#fee2e2", "#b91c1c"),
        ("12. Implement Scikit-learn Isolation Forest Anomaly Detection", "#fee2e2", "#b91c1c"),
        ("13. Integrate All 9 ChronoSat Frontend & Backend Modules", "#f1f5f9", "#334155"),
        ("14. Execute Unit, API & Scenario Integration Tests (Pytest/Vite)", "#f1f5f9", "#334155"),
        ("15. Prepare Academic Report, PPT, Poster, Viva & Learning Guides", "#f1f5f9", "#334155"),
    ]

    y = 14.3
    for idx, (label, fc, ec) in enumerate(steps):
        _draw_box(ax, 1.3, y, 7.4, 0.68, label, fc=fc, ec=ec, fs=9.5, bold=True)
        if idx < len(steps) - 1:
            _arrow(ax, 5.0, y, 5.0, y - 0.25)
        y -= 0.95

    fig.tight_layout()
    fig.savefig(OUT_DIR / "methodology_flowchart.png", bbox_inches="tight")
    plt.close(fig)


def generate_system_architecture():
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=180)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")

    ax.text(
        6, 7.6,
        "ChronoSat System Architecture — Satellite Panel Digital Twin",
        ha="center", va="center", fontsize=14, fontweight="bold", color="#0f172a"
    )

    # Layer 1: Presentation
    _draw_box(ax, 0.5, 5.7, 11.0, 1.4, "", fc="#eff6ff", ec="#2563eb")
    ax.text(6.0, 6.85, "Presentation Layer — ChronoSat React + TypeScript + Vite (9 Modules)", ha="center", fontsize=10.5, fontweight="bold", color="#1e3a8a")
    _draw_box(ax, 0.8, 5.9, 3.2, 0.72, "Dashboard, Material Library,\nExperiment Workbench & Math UI", fc="#ffffff", ec="#3b82f6", fs=8.8)
    _draw_box(ax, 4.4, 5.9, 3.2, 0.72, "Three.js / React Three Fiber\n3D CAD & Digital Twin Viewer", fc="#ffffff", ec="#3b82f6", fs=8.8)
    _draw_box(ax, 8.0, 5.9, 3.2, 0.72, "Plotly Interactive Charts,\nMonitoring & Alerts Views", fc="#ffffff", ec="#3b82f6", fs=8.8)

    # Layer 2: CAD Asset Pipeline
    _draw_box(ax, 0.5, 4.1, 3.4, 1.15, "CAD Layer\nFusion 360 Python API Script\n+ STL Mesh Generator\n(Top / Core / Bottom STLs)", fc="#dcfce7", ec="#15803d", fs=8.8, bold=True)

    # Layer 3: FastAPI Backend
    _draw_box(ax, 4.2, 2.2, 7.3, 3.05, "", fc="#fefce8", ec="#ca8a04")
    ax.text(7.85, 4.98, "Application & Intelligence Layer — Python + FastAPI", ha="center", fontsize=10.5, fontweight="bold", color="#854d0e")
    _draw_box(ax, 4.5, 3.9, 3.2, 0.85, "REST API Router (/api/*)\n& Pydantic Validation", fc="#ffffff", ec="#ca8a04", fs=8.8)
    _draw_box(ax, 8.0, 3.9, 3.2, 0.85, "Simulation Engine\n(4 Scenarios + Controlled Noise)", fc="#ffffff", ec="#ca8a04", fs=8.8)
    _draw_box(ax, 4.5, 2.5, 2.1, 1.05, "Material Catalog &\nNumPy Mechanics\n(ΔL, m, σ, ε, RMS)", fc="#ffffff", ec="#ca8a04", fs=8.4)
    _draw_box(ax, 6.8, 2.5, 2.1, 1.05, "Rule-Based Monitor\n(Healthy / Warning /\nAbnormal)", fc="#ffffff", ec="#dc2626", fs=8.4)
    _draw_box(ax, 9.1, 2.5, 2.1, 1.05, "Scikit-learn\nIsolation Forest\n(Anomaly Detection)", fc="#ffffff", ec="#7c3aed", fs=8.4)

    # Layer 4: Data Layer
    _draw_box(ax, 0.5, 0.5, 11.0, 1.2, "Data & Persistence Layer — SQLite Database + SQLAlchemy ORM + Pandas Analytics\nTables: simulation_runs  |  sensor_readings  |  alert_records  |  threshold_configs", fc="#f1f5f9", ec="#475569", fs=9.5, bold=True)

    _arrow(ax, 2.2, 5.25, 5.5, 5.9)
    _arrow(ax, 6.0, 5.7, 6.0, 4.75)
    _arrow(ax, 6.0, 4.75, 6.0, 5.7)
    _arrow(ax, 7.85, 2.2, 7.85, 1.7)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "system_architecture.png", bbox_inches="tight")
    plt.close(fig)


def generate_data_flow_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=180)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.5)
    ax.axis("off")

    ax.text(
        6, 6.1,
        "End-to-End Data Flow Diagram (Single Atomic Telemetry Pipeline)",
        ha="center", va="center", fontsize=14, fontweight="bold", color="#0f172a"
    )

    _draw_box(ax, 0.4, 3.6, 2.1, 1.3, "1. Scenario & Params\n(Normal, High Temp,\nHigh Vib, Abnormal)", fc="#e0f2fe", ec="#0284c7", fs=8.8, bold=True)
    _draw_box(ax, 3.0, 3.6, 2.2, 1.3, "2. Simulation Step\nSynthetic T, Vib Waveform\n& Extra Compliance", fc="#fef3c7", ec="#b45309", fs=8.8, bold=True)
    _draw_box(ax, 5.7, 3.6, 2.4, 1.3, "3. Material Math (NumPy)\nΔL, Mass, Stress, Strain,\nRMS & Displacement", fc="#dcfce7", ec="#15803d", fs=8.8, bold=True)
    _draw_box(ax, 8.7, 4.2, 2.8, 1.0, "4a. Rule-Based Monitor\nHealthy / Warning / Abnormal", fc="#fee2e2", ec="#b91c1c", fs=8.8, bold=True)
    _draw_box(ax, 8.7, 2.8, 2.8, 1.0, "4b. Isolation Forest ML\nNormal vs Anomaly + Score", fc="#ede9fe", ec="#6d28d9", fs=8.8, bold=True)

    _draw_box(ax, 3.2, 0.9, 5.6, 1.15, "5. SQLite Persistence (SQLAlchemy)\nAtomic commit: SensorReading + AlertRecord + SimulationRun", fc="#f1f5f9", ec="#334155", fs=9.2, bold=True)
    _draw_box(ax, 9.2, 0.9, 2.4, 1.15, "6. Synchronized UI\nDashboard, 3D Twin,\nPlotly Charts & Alerts", fc="#eff6ff", ec="#2563eb", fs=8.8, bold=True)

    _arrow(ax, 2.5, 4.25, 3.0, 4.25)
    _arrow(ax, 5.2, 4.25, 5.7, 4.25)
    _arrow(ax, 8.1, 4.45, 8.7, 4.7)
    _arrow(ax, 8.1, 4.05, 8.7, 3.3)
    _arrow(ax, 10.1, 4.2, 6.5, 2.05)
    _arrow(ax, 10.1, 2.8, 6.8, 2.05)
    _arrow(ax, 8.8, 1.48, 9.2, 1.48)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "data_flow_diagram.png", bbox_inches="tight")
    plt.close(fig)


def generate_material_summary_chart():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=180)

    # Subplot 1: Yield Strength & Thermal Conductivity
    ax1 = axes[0]
    metrics = ["Yield Strength\n(MPa)", "Thermal Cond.\n(W/m·K)", "Young's Mod. ×2\n(GPa × 2)"]
    v_6061 = [276, 167, 68.9 * 2]
    v_5052 = [193, 138, 70.3 * 2]
    x = [0, 1, 2]
    ax1.bar([i - 0.18 for i in x], v_6061, width=0.35, label="Al 6061-T6 (Selected)", color="#2563eb")
    ax1.bar([i + 0.18 for i in x], v_5052, width=0.35, label="Al 5052-H32 (Candidate)", color="#64748b")
    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics, fontsize=9)
    ax1.set_title("Face-Sheet Alloy Property Comparison", fontweight="bold")
    ax1.legend(fontsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    # Subplot 2: Mass comparison
    ax2 = axes[1]
    labels = ["Solid 6061-T6\n(15 mm Plate)", "Honeycomb Sandwich\n(Faces + 5052 Core)"]
    masses = [2.430, 0.3802]
    bars = ax2.bar(labels, masses, color=["#94a3b8", "#16a34a"], width=0.5)
    ax2.set_ylabel("Mass (kg)", fontsize=9.5)
    ax2.set_title("300×200×15 mm Panel Mass Savings (~84.4%)", fontweight="bold")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for b, m in zip(bars, masses):
        ax2.text(b.get_x() + b.get_width() / 2, m + 0.06, f"{m:.3f} kg", ha="center", fontweight="bold", fontsize=9.5)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "material_and_scenario_summary.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    generate_methodology_flowchart()
    generate_system_architecture()
    generate_data_flow_diagram()
    generate_material_summary_chart()
    print("Generated all diagrams in:", OUT_DIR)
