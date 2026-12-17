"""
Run an end-to-end verification against the FastAPI application (ASGI TestClient with full lifespan)
and plot the actual observed scenario telemetry into docs/diagrams/scenario_simulation_results.png.
"""

import json
import sys
from pathlib import Path
import matplotlib.pyplot as plt
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.main import app  # noqa: E402

OUT_PNG = ROOT / "docs" / "diagrams" / "scenario_simulation_results.png"
OUT_JSON = ROOT / "docs" / "diagrams" / "observed_test_results.json"


def main():
    with TestClient(app) as client:
        health = client.get("/api/health").json()
        assert health["status"] == "ok"

        client.post("/api/simulation/reset?clear_history=true").raise_for_status()

        scenario_traces = {}
        for sc in ("normal", "high_temperature", "high_vibration", "abnormal_damage"):
            client.post("/api/simulation/scenario", json={"scenario": sc}).raise_for_status()
            ticks = []
            for _ in range(10):
                snap = client.post("/api/simulation/step").json()
                ticks.append(snap)
            scenario_traces[sc] = ticks

        analytics = client.get("/api/analytics/history?limit=100").json()
        alerts = client.get("/api/alerts?limit=100").json()
        sims = client.get("/api/simulations?limit=20").json()
        dashboard = client.get("/api/dashboard").json()

        OUT_JSON.write_text(
            json.dumps(
                {
                    "health": health,
                    "scenario_summary": analytics["scenario_summary"],
                    "alerts_count": alerts["count"],
                    "simulations_count": sims["count"],
                    "dashboard_summary": dashboard["summary"],
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), dpi=180)
    colors = {
        "normal": "#16a34a",
        "high_temperature": "#ea580c",
        "high_vibration": "#2563eb",
        "abnormal_damage": "#dc2626",
    }
    labels = {
        "normal": "Normal",
        "high_temperature": "High Temp",
        "high_vibration": "High Vib",
        "abnormal_damage": "Abnormal",
    }

    for sc, ticks in scenario_traces.items():
        xs = [t["tick"] for t in ticks]
        axes[0].plot(xs, [t["temperature_c"] for t in ticks], marker="o", ms=3.5, color=colors[sc], label=labels[sc])
        axes[1].plot(xs, [t["vibration_rms_ms2"] for t in ticks], marker="o", ms=3.5, color=colors[sc], label=labels[sc])
        axes[2].plot(xs, [t["displacement_mm"] for t in ticks], marker="o", ms=3.5, color=colors[sc], label=labels[sc])

    axes[0].set_title("Simulated Temperature (°C)", fontweight="bold")
    axes[0].set_xlabel("Tick")
    axes[0].set_ylabel("°C")
    axes[0].grid(True, alpha=0.35)

    axes[1].set_title("Vibration RMS (m/s²)", fontweight="bold")
    axes[1].set_xlabel("Tick")
    axes[1].set_ylabel("m/s²")
    axes[1].grid(True, alpha=0.35)

    axes[2].set_title("Total Displacement (mm)", fontweight="bold")
    axes[2].set_xlabel("Tick")
    axes[2].set_ylabel("mm")
    axes[2].grid(True, alpha=0.35)
    axes[2].legend(fontsize=8.5, loc="upper left")

    fig.suptitle("Observed Backend Simulation Outputs Across 4 Operating Scenarios", fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(OUT_PNG, bbox_inches="tight")
    plt.close(fig)
    print(f"Captured scenario outputs -> {OUT_PNG} & {OUT_JSON}")


if __name__ == "__main__":
    main()
