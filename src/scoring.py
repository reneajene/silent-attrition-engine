import numpy as np
import pandas as pd

def compute_ears(df: pd.DataFrame) -> pd.DataFrame:
    """
    EARS™ = Employee Attrition Risk Score (0-100)
    Explainable risk scoring using early-warning signals.
    """

    out = df.copy()

    # Subscores (0..1) using explainable caps
    overtime = np.clip(out["avg_weekly_overtime_hours"] / 12, 0, 1)
    absence = np.clip(out["absence_days_last_90"] / 10, 0, 1)
    manager_shock = np.clip(out["manager_changes_last_12m"] / 3, 0, 1)
    promo_stall = 1 - out["promotion_in_last_24m"].astype(float)  # 1 if no promotion
    low_training = 1 - np.clip(out["training_hours_last_6m"] / 25, 0, 1)
    commute = np.clip(out["commute_km"] / 50, 0, 1)
    perf_drop = np.clip(np.maximum(0, -out["performance_delta"]) / 1.5, 0, 1)

    # Weighted score (weights are part of your "framework")
    raw = (
        0.18 * overtime
        + 0.14 * absence
        + 0.18 * manager_shock
        + 0.16 * promo_stall
        + 0.12 * low_training
        + 0.10 * commute
        + 0.12 * perf_drop
    )

    out["ears_score"] = (raw * 100).round(1)

    # Risk tiers (simple, executive-friendly)
    out["risk_tier"] = pd.cut(
    out["ears_score"],
    bins=[-0.1, 30, 48, 62, 100.1],
    labels=["Low", "Medium", "High", "Critical"]
)

    # Named early-warning signals (binary flags)
    out["signal_manager_shock"] = (out["manager_changes_last_12m"] >= 2).astype(int)
    out["signal_overtime_creep"] = (out["avg_weekly_overtime_hours"] >= 8).astype(int)
    out["signal_promotion_stall"] = (out["promotion_in_last_24m"] == 0).astype(int)
    out["signal_performance_slide"] = (out["performance_delta"] <= -0.5).astype(int)
    out["signal_absence_spike"] = (out["absence_days_last_90"] >= 5).astype(int)

    return out
