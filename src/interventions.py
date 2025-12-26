import pandas as pd
from src.scoring import compute_ears

# Conservative UK replacement cost estimate
REPLACEMENT_COST_GBP = 12000


def apply_interventions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Applies a bundle of realistic retention interventions:
    - Overtime reduction
    - Increased training access
    - Improved manager stability
    """
    out = df.copy()

    # Intervention 1: reduce overtime pressure
    out["avg_weekly_overtime_hours"] = (out["avg_weekly_overtime_hours"] * 0.8).round(1)

    # Intervention 2: expand training access
    out["training_hours_last_6m"] = (out["training_hours_last_6m"] + 6).clip(0, 60)

    # Intervention 3: improve manager stability
    out["manager_changes_last_12m"] = (out["manager_changes_last_12m"] - 1).clip(0, 3)

    return out


def simulate_retention_impact(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compares attrition risk before and after intervention.
    """
    baseline = compute_ears(df)
    intervened = compute_ears(apply_interventions(df))

    results = pd.DataFrame({
        "employee_id": df["employee_id"],
        "ears_before": baseline["ears_score"],
        "tier_before": baseline["risk_tier"].astype(str),
        "ears_after": intervened["ears_score"],
        "tier_after": intervened["risk_tier"].astype(str),
        "risk_change": (intervened["ears_score"] - baseline["ears_score"]).round(1),
    })

    return results


def estimate_financial_impact(sim_df: pd.DataFrame) -> dict:
    """
    Estimates avoided attrition and cost savings.
    """
    n = len(sim_df)

    # Count employees moving out of High/Critical risk
    before_high = sim_df["tier_before"].isin(["High", "Critical"]).sum()
    after_high = sim_df["tier_after"].isin(["High", "Critical"]).sum()

    avoided_cases = max(0, before_high - after_high)

    savings = avoided_cases * REPLACEMENT_COST_GBP

    return {
        "employees_analysed": n,
        "high_risk_before": before_high,
        "high_risk_after": after_high,
        "avoided_attrition_cases_est": avoided_cases,
        "estimated_savings_gbp": savings
    }
