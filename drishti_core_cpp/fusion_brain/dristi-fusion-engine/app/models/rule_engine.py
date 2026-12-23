from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(slots=True)
class RuleConfig:
    enable_anpr: bool
    additive_weight_late_night: float
    additive_weight_anpr_match: float


def apply_additive_constraints(
    base_probability: float,
    feature_vector: np.ndarray,
    config: RuleConfig,
    anpr_watchlist_match: bool = False,
) -> tuple[float, list[str]]:
    reasons: list[str] = []
    additive = 0.0

    loitering_count = feature_vector[1]
    nighttime_flag = feature_vector[12]
    ward_risk = feature_vector[13]

    if loitering_count >= 3 and nighttime_flag >= 1 and ward_risk >= 0.7:
        additive += config.additive_weight_late_night
        reasons.append("late_night_loitering_high_risk_ward")

    if config.enable_anpr and anpr_watchlist_match:
        additive += config.additive_weight_anpr_match
        reasons.append("anpr_watchlist_match")

    final_probability = float(min(1.0, max(0.0, base_probability + additive)))
    return final_probability, reasons


def map_action_level(probability: float) -> str:
    if probability < 0.40:
        return "NORMAL"
    if probability < 0.60:
        return "WATCH"
    if probability < 0.75:
        return "ADVISORY"
    if probability < 0.90:
        return "ALERT"
    return "CRITICAL"
