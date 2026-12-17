"""ChronoSat FastAPI application entrypoint with lifecycle DB init and background simulation loop."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router as api_router
from .database import Base, engine, ensure_schema_columns
from .simulation.engine import simulation_engine


async def _simulation_loop() -> None:
    while True:
        try:
            if simulation_engine.running:
                simulation_engine.step()
                interval = max(0.2, 1.0 / max(0.2, simulation_engine.speed_hz))
            else:
                interval = 0.25
            await asyncio.sleep(interval)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_schema_columns()
    simulation_engine.initialize_from_db()
    task = asyncio.create_task(_simulation_loop())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="ChronoSat Digital Twin API",
    description=(
        "ChronoSat: Digital Twin Software for Material Behaviour Analysis and Structural Health "
        "Monitoring of a Lightweight Satellite Panel."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
