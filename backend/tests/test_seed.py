"""Tests for idempotent synthetic engineering investigation seeding."""

from app.models import AlertRecord, SavedExperiment, SensorReading
from app.seed_history import seed_investigation_history
from app.database import SessionLocal


def test_seed_history_and_idempotency():
    first = seed_investigation_history(clean_first=True)
    assert first["seeded"] is True
    assert first["created_historical"] == 30
    assert first["created_demonstration"] == 3
    assert first["health_distribution"] == {"Healthy": 11, "Warning": 11, "Abnormal": 11}
    assert first["saved_experiments"] == 33
    assert first["sensor_readings"] == 33

    # Re-running without clean_first must be a no-op (idempotent)
    second = seed_investigation_history(clean_first=False)
    assert second["seeded"] is False
    assert second["saved_experiments"] == 33
    assert second["sensor_readings"] == 33

    with SessionLocal() as db:
        demo_names = [
            r[0]
            for r in db.query(SavedExperiment.name)
            .filter(SavedExperiment.name.in_([
                "Normal Reference Demo",
                "Thermal Warning Demo",
                "Critical Condition Demo",
            ]))
            .all()
        ]
        assert len(demo_names) == 3
        assert db.query(AlertRecord).count() >= 22
        assert db.query(SensorReading).count() == 33
