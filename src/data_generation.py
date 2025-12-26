import numpy as np
import pandas as pd

def _sigmoid(x):
    return 1 / (1 + np.exp(-x))

def generate_hr_dataset(n: int = 2500, seed: int = 42) -> pd.DataFrame:
    """
    Generates a privacy-safe, realistic HR dataset for the Silent Attrition Engine.
    Includes behavioural drift and organisational friction signals.
    """
    rng = np.random.default_rng(seed)

    departments = ["Technology", "Finance", "Operations", "Customer Service", "HR", "Sales", "Risk & Compliance"]
    job_families = ["Analyst", "Engineer", "Operations", "Support", "Specialist", "Manager"]
    locations = ["London", "Manchester", "Birmingham", "Leeds", "Glasgow", "Bristol", "Remote/Hybrid"]

    df = pd.DataFrame({
        "employee_id": [f"E{100000+i}" for i in range(n)],
        "age": rng.integers(21, 60, n),
        "tenure_months": rng.integers(1, 180, n),
        "department": rng.choice(departments, n, p=[0.22,0.12,0.18,0.18,0.08,0.14,0.08]),
        "job_family": rng.choice(job_families, n, p=[0.22,0.20,0.18,0.16,0.14,0.10]),
        "location": rng.choice(locations, n, p=[0.30,0.12,0.10,0.10,0.08,0.10,0.20]),
    })

    # Pay band + salary (approx UK feel; not exact)
    pay_band = rng.choice(["A", "B", "C", "D", "E"], n, p=[0.18, 0.30, 0.28, 0.18, 0.06])
    base_salary = (
        np.select(
            [pay_band=="A", pay_band=="B", pay_band=="C", pay_band=="D", pay_band=="E"],
            [rng.normal(26000, 2500, n), rng.normal(32000, 3500, n), rng.normal(42000, 5000, n),
             rng.normal(55000, 7000, n), rng.normal(80000, 12000, n)]
        )
    )
    df["pay_band"] = pay_band
    df["salary_gbp"] = np.clip(base_salary, 20000, 140000).round(0)

    # Behavioural signals
    df["avg_weekly_overtime_hours"] = np.clip(rng.normal(3.5, 3.0, n), 0, 20).round(1)
    df["absence_days_last_90"] = np.clip(rng.poisson(1.4, n), 0, 25)
    df["manager_changes_last_12m"] = rng.choice([0,1,2,3], n, p=[0.68,0.22,0.08,0.02])
    df["internal_transfers_last_12m"] = rng.choice([0,1,2], n, p=[0.83,0.15,0.02])
    df["training_hours_last_6m"] = np.clip(rng.normal(10, 8, n), 0, 60).round(0)
    df["promotion_in_last_24m"] = rng.choice([0,1], n, p=[0.78,0.22])

    # Performance trend
    base_perf = np.clip(rng.normal(3.1, 0.6, n), 1.0, 5.0)
    drift = (
        -0.05 * df["avg_weekly_overtime_hours"].values
        -0.04 * df["absence_days_last_90"].values
        -0.25 * df["manager_changes_last_12m"].values
        +0.02 * df["training_hours_last_6m"].values
        +0.35 * df["promotion_in_last_24m"].values
        + rng.normal(0, 0.4, n)
    )
    df["performance_rating_start"] = np.clip(base_perf, 1, 5).round(1)
    df["performance_rating_end"] = np.clip(base_perf + drift/10, 1, 5).round(1)
    df["performance_delta"] = (df["performance_rating_end"] - df["performance_rating_start"]).round(1)

    # Engagement proxies (privacy-safe)
    df["after_hours_messages_per_week"] = np.clip(rng.normal(4, 4, n) + 0.6*df["avg_weekly_overtime_hours"], 0, 40).round(0)
    df["meeting_hours_per_week"] = np.clip(rng.normal(10, 6, n), 0, 35).round(1)

    # Commute distance proxy
    df["commute_km"] = np.clip(rng.normal(16, 12, n), 0, 80).round(1)

    # Label: attrition within 12 months
    z = (
        0.10 * df["avg_weekly_overtime_hours"]
        + 0.55 * np.maximum(0, -df["performance_delta"])
        + 0.08 * df["absence_days_last_90"]
        + 0.40 * df["manager_changes_last_12m"]
        + 0.25 * (1 - df["promotion_in_last_24m"])
        + 0.02 * df["commute_km"]
        - 0.03 * df["training_hours_last_6m"]
        - 0.01 * (df["tenure_months"] / 12)
        + rng.normal(0, 0.6, n)
    )
    p = _sigmoid(z - 1.8)
    df["attrition_12m"] = (rng.random(n) < p).astype(int)

    return df