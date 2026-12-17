"""SQLite database engine, session management, and safe schema migration helper."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_schema_columns() -> None:
    """Add new ChronoSat Phase-2 columns if upgrading an existing SQLite database."""
    migrations = [
        ("simulation_runs", "source_mode", "VARCHAR(30) NOT NULL DEFAULT 'scenario_simulation'"),
        ("simulation_runs", "experiment_name", "VARCHAR(120)"),
        ("sensor_readings", "source_mode", "VARCHAR(30) NOT NULL DEFAULT 'scenario_simulation'"),
        ("sensor_readings", "experiment_name", "VARCHAR(120)"),
    ]
    with engine.begin() as conn:
        for table, col, ddl in migrations:
            existing = [
                row[1]
                for row in conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
            ]
            if existing and col not in existing:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
