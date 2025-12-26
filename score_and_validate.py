import pandas as pd
from src.scoring import compute_ears

# Load data
df = pd.read_csv("data/raw/hr_silent_attrition_engine.csv")

# Score
scored = compute_ears(df)

# Save processed version
scored.to_csv("data/processed/hr_scored_with_ears.csv", index=False)

print("Saved: data/processed/hr_scored_with_ears.csv")
print("\nOverall attrition rate:", round(scored["attrition_12m"].mean(), 4))

print("\nRisk tier distribution (proportion):")
print((scored["risk_tier"].value_counts(normalize=True).sort_index()).round(4))

print("\nAttrition rate by risk tier (this should increase with tier):")
print((scored.groupby("risk_tier")["attrition_12m"].mean().sort_index()).round(4))

print("\nTop 10 highest-risk employees:")
print(scored.sort_values("ears_score", ascending=False)[
    ["employee_id", "ears_score", "risk_tier", "attrition_12m",
     "avg_weekly_overtime_hours", "absence_days_last_90", "manager_changes_last_12m",
     "promotion_in_last_24m", "training_hours_last_6m", "performance_delta", "commute_km"]
].head(10))
