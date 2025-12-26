import pandas as pd
from src.interventions import simulate_retention_impact, estimate_financial_impact

# Load scored data
df = pd.read_csv("data/raw/hr_silent_attrition_engine.csv")

# Run simulation
sim_results = simulate_retention_impact(df)

# Save results
sim_results.to_csv("data/processed/intervention_simulation_results.csv", index=False)

impact = estimate_financial_impact(sim_results)

print("=== Intervention Simulation Results ===")
for k, v in impact.items():
    print(f"{k}: {v}")
