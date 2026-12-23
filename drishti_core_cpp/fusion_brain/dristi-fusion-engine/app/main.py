from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any

from fastapi import FastAPI

from app.api.routes import router
from app.config import Settings, get_settings
from app.core.feature_store import RollingFeatureStore, WardRiskStore
from app.core.h3_indexer import lat_lng_to_cell
from app.core.schemas import IngestionEnvelope
from app.models.rule_engine import RuleConfig, apply_additive_constraints, map_action_level
from app.models.xgboost_model import CalibratedThreatModel


class FusionEngineService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.queue: asyncio.Queue[IngestionEnvelope] = asyncio.Queue(maxsize=10000)

        self.ward_risk_store = WardRiskStore(settings.ward_risk_path_abs)
        self.feature_store = RollingFeatureStore(
            window_minutes=settings.window_minutes,
            h3_resolution=settings.h3_resolution,
            ward_risk_store=self.ward_risk_store,
        )
        self.model = CalibratedThreatModel(
            model_path=settings.model_path_abs,
            calibrator_path=settings.calibrator_path_abs,
            synthetic_data_path=settings.synthetic_train_path_abs,
            random_seed=settings.random_seed,
            synthetic_rows=settings.synthetic_train_rows,
        )
        self.rule_config = RuleConfig(
            enable_anpr=settings.enable_anpr,
            additive_weight_late_night=settings.additive_weight_late_night,
            additive_weight_anpr_match=settings.additive_weight_anpr_match,
        )
        self._worker_task: asyncio.Task[Any] | None = None

    async def start(self) -> None:
        self.model.load_or_train()
        self._worker_task = asyncio.create_task(self._consume_ingestion_queue())

    async def stop(self) -> None:
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass

    async def enqueue(self, payload: IngestionEnvelope) -> None:
        await self.queue.put(payload)

    async def _consume_ingestion_queue(self) -> None:
        while True:
            payload = await self.queue.get()
            try:
                self._process_payload(payload)
            finally:
                self.queue.task_done()

    def _process_payload(self, payload: IngestionEnvelope) -> None:
        self.feature_store.ingest_event(payload.telemetry)

        # Tier 2 placeholders remain inert unless explicitly enabled.
        if payload.anpr and self.settings.enable_anpr:
            _ = payload.anpr.watchlist_match
        if payload.density and self.settings.enable_density:
            _ = payload.density.grid_score

    def lat_lng_to_cell(self, latitude: float, longitude: float) -> str:
        return lat_lng_to_cell(latitude, longitude, self.settings.h3_resolution)

    def predict_for_cell(self, cell_id: str, anpr_watchlist_match: bool = False) -> dict[str, Any]:
        vector = self.feature_store.build_feature_vector(cell_id, now=datetime.now(UTC))
        base_probability = self.model.predict_proba(vector)
        final_probability, reasons = apply_additive_constraints(
            base_probability,
            vector,
            self.rule_config,
            anpr_watchlist_match=anpr_watchlist_match,
        )
        action_level = map_action_level(final_probability)

        return {
            "cell_id": cell_id,
            "base_probability": round(base_probability, 4),
            "final_probability": round(final_probability, 4),
            "additive_reasons": reasons,
            "action_level": action_level,
            "feature_vector": [round(float(v), 6) for v in vector.tolist()],
        }


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    engine = FusionEngineService(settings)
    await engine.start()
    app.state.engine = engine
    yield
    await engine.stop()


def create_app() -> FastAPI:
    app = FastAPI(title="DRISTI Fusion Engine", version="1.0.0", lifespan=lifespan)
    app.include_router(router)
    return app


app = create_app()
