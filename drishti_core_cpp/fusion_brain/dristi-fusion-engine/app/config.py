from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DRISTI Fusion Engine"
    env: str = "development"
    log_level: str = "INFO"
    api_key: str = ""

    host: str = "0.0.0.0"
    port: int = 8000

    mqtt_host: str = "mosquitto"
    mqtt_port: int = 1883
    mqtt_topic: str = "dristi/edge/telemetry"

    h3_resolution: int = 9
    window_minutes: int = 15

    enable_anpr: bool = False
    enable_density: bool = False

    additive_weight_late_night: float = 0.15
    additive_weight_anpr_match: float = 0.25

    model_path: str = "app/models/saved_models/baseline_v1_SYNTHETIC.json"
    calibrator_path: str = "app/models/saved_models/baseline_v1_calibrator_SYNTHETIC.joblib"
    synthetic_train_path: str = "app/data/synthetic_train_SYNTHETIC.csv"
    ward_risk_path: str = "app/data/census_wards.geojson"

    random_seed: int = 42
    synthetic_train_rows: int = Field(default=2500, ge=500)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def model_path_abs(self) -> Path:
        return Path(self.model_path)

    @property
    def calibrator_path_abs(self) -> Path:
        return Path(self.calibrator_path)

    @property
    def synthetic_train_path_abs(self) -> Path:
        return Path(self.synthetic_train_path)

    @property
    def ward_risk_path_abs(self) -> Path:
        return Path(self.ward_risk_path)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
