from datetime import datetime
from enum import Enum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


FORBIDDEN_MEDIA_KEYS = {
    "raw_frame",
    "frame_data",
    "video_bytes",
    "image",
    "face_image",
    "face_embedding",
    "biometric_vector",
}


class BehaviorCategory(str, Enum):
    NORMAL = "NORMAL"
    LOITERING = "LOITERING"
    CIRCLING = "CIRCLING"
    FLEEING = "FLEEING"


class EdgeTelemetryEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: UUID
    track_id: str = Field(min_length=1, max_length=64)
    camera_id: str = Field(min_length=1, max_length=64)
    zone_code: str = Field(min_length=1, max_length=32)

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    behavior: BehaviorCategory
    dwell_seconds: int = Field(ge=0, le=86400)
    timestamp_utc: datetime


class PublicContextRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ward_code: str = Field(min_length=1, max_length=32)
    census_risk_score: float = Field(ge=0, le=1)
    ncrb_multiplier: float = Field(ge=0, le=2)


class ANPRWatchlistSignal(BaseModel):
    model_config = ConfigDict(extra="forbid")

    plate_hash: str = Field(min_length=32, max_length=128)
    watchlist_match: bool = False


class DensitySignal(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str = Field(min_length=1, max_length=64)
    grid_score: float = Field(ge=0, le=1)


class IngestionEnvelope(BaseModel):
    model_config = ConfigDict(extra="allow")

    telemetry: EdgeTelemetryEvent
    context: PublicContextRecord | None = None
    anpr: ANPRWatchlistSignal | None = None
    density: DensitySignal | None = None
    data_origin: Literal["ACTIVE", "SYNTHETIC"] = "ACTIVE"

    @model_validator(mode="before")
    @classmethod
    def reject_biometric_payloads(cls, values: dict):
        payload_keys = set(values.keys())
        blocked = payload_keys.intersection(FORBIDDEN_MEDIA_KEYS)
        if blocked:
            blocked_keys = ", ".join(sorted(blocked))
            raise ValueError(f"Raw media/biometric fields are forbidden: {blocked_keys}")
        telemetry = values.get("telemetry")
        if isinstance(telemetry, dict):
            nested_blocked = set(telemetry.keys()).intersection(FORBIDDEN_MEDIA_KEYS)
            if nested_blocked:
                blocked_keys = ", ".join(sorted(nested_blocked))
                raise ValueError(f"Raw media/biometric fields are forbidden: {blocked_keys}")
        return values


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cell_id: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    anpr_watchlist_match: bool = False


class PredictResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cell_id: str
    base_probability: float
    final_probability: float
    additive_reasons: list[str]
    action_level: str
    feature_vector: list[float]
