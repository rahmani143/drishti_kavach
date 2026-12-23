from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from xgboost import XGBClassifier


FEATURE_COLUMNS = [
    "total_event_count",
    "loitering_count",
    "circling_count",
    "fleeing_count",
    "max_dwell_time",
    "avg_dwell_time",
    "unique_track_count",
    "hour_sin",
    "hour_cos",
    "dow_sin",
    "dow_cos",
    "weekend_flag",
    "nighttime_flag",
    "ward_risk",
    "ncrb_multiplier",
    "loitering_night_interaction",
]


class CalibratedThreatModel:
    def __init__(
        self,
        model_path: Path,
        calibrator_path: Path,
        synthetic_data_path: Path,
        random_seed: int,
        synthetic_rows: int,
    ):
        self.model_path = model_path
        self.calibrator_path = calibrator_path
        self.synthetic_data_path = synthetic_data_path
        self.random_seed = random_seed
        self.synthetic_rows = synthetic_rows

        self._base_model: XGBClassifier | None = None
        self._calibrated_model: CalibratedClassifierCV | None = None

    def load_or_train(self) -> None:
        if self.calibrator_path.exists():
            self._calibrated_model = joblib.load(self.calibrator_path)
            return

        X, y = self._load_or_generate_training_data()

        base_model = XGBClassifier(
            n_estimators=180,
            max_depth=5,
            learning_rate=0.06,
            subsample=0.9,
            colsample_bytree=0.9,
            objective="binary:logistic",
            eval_metric="logloss",
            random_state=self.random_seed,
        )
        base_model.fit(X, y)

        calibrated_model = CalibratedClassifierCV(base_model, method="sigmoid", cv=3)
        calibrated_model.fit(X, y)

        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        self.synthetic_data_path.parent.mkdir(parents=True, exist_ok=True)

        base_model.save_model(self.model_path)
        joblib.dump(calibrated_model, self.calibrator_path)

        self._base_model = base_model
        self._calibrated_model = calibrated_model

    def predict_proba(self, feature_vector: np.ndarray) -> float:
        if self._calibrated_model is None:
            raise RuntimeError("Model not loaded.")
        values = self._calibrated_model.predict_proba(feature_vector.reshape(1, -1))[0, 1]
        return float(np.clip(values, 0.0, 1.0))

    def _load_or_generate_training_data(self) -> tuple[np.ndarray, np.ndarray]:
        if self.synthetic_data_path.exists():
            df = pd.read_csv(self.synthetic_data_path)
            if all(col in df.columns for col in FEATURE_COLUMNS) and "label" in df.columns:
                X = df[FEATURE_COLUMNS].to_numpy(dtype=float)
                y = df["label"].to_numpy(dtype=int)
                if len(df) >= 500:
                    return X, y

        df = self._generate_synthetic_dataframe(self.synthetic_rows)
        df.to_csv(self.synthetic_data_path, index=False)
        X = df[FEATURE_COLUMNS].to_numpy(dtype=float)
        y = df["label"].to_numpy(dtype=int)
        return X, y

    def _generate_synthetic_dataframe(self, rows: int) -> pd.DataFrame:
        rng = np.random.default_rng(self.random_seed)

        total_event_count = rng.integers(0, 40, rows)
        loitering_count = rng.integers(0, 20, rows)
        circling_count = rng.integers(0, 10, rows)
        fleeing_count = rng.integers(0, 6, rows)

        max_dwell_time = rng.integers(5, 2000, rows)
        avg_dwell_time = rng.integers(1, 900, rows)
        unique_track_count = rng.integers(1, 50, rows)

        hour = rng.integers(0, 24, rows)
        day = rng.integers(0, 7, rows)

        hour_angle = 2.0 * np.pi * hour / 24.0
        dow_angle = 2.0 * np.pi * day / 7.0

        hour_sin = np.sin(hour_angle)
        hour_cos = np.cos(hour_angle)
        dow_sin = np.sin(dow_angle)
        dow_cos = np.cos(dow_angle)

        weekend_flag = (day >= 5).astype(float)
        nighttime_flag = ((hour >= 22) | (hour <= 4)).astype(float)

        ward_risk = rng.uniform(0.1, 1.0, rows)
        ncrb_multiplier = rng.uniform(0.1, 1.5, rows)
        loitering_night_interaction = loitering_count * nighttime_flag

        logits = (
            0.06 * total_event_count
            + 0.18 * loitering_count
            + 0.12 * circling_count
            + 0.28 * fleeing_count
            + 0.0015 * max_dwell_time
            + 0.0020 * avg_dwell_time
            + 0.35 * ward_risk
            + 0.25 * ncrb_multiplier
            + 0.15 * loitering_night_interaction
            - 4.2
        )
        probs = 1.0 / (1.0 + np.exp(-logits))
        labels = (rng.uniform(0.0, 1.0, rows) < probs).astype(int)

        return pd.DataFrame(
            {
                "total_event_count": total_event_count,
                "loitering_count": loitering_count,
                "circling_count": circling_count,
                "fleeing_count": fleeing_count,
                "max_dwell_time": max_dwell_time,
                "avg_dwell_time": avg_dwell_time,
                "unique_track_count": unique_track_count,
                "hour_sin": hour_sin,
                "hour_cos": hour_cos,
                "dow_sin": dow_sin,
                "dow_cos": dow_cos,
                "weekend_flag": weekend_flag,
                "nighttime_flag": nighttime_flag,
                "ward_risk": ward_risk,
                "ncrb_multiplier": ncrb_multiplier,
                "loitering_night_interaction": loitering_night_interaction,
                "label": labels,
                "dataset_label": "SYNTHETIC",
            }
        )
