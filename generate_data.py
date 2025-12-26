from src.data_generation import generate_hr_dataset

df = generate_hr_dataset(n=2500, seed=42)
df.to_csv("data/raw/hr_silent_attrition_engine.csv", index=False)

print("Saved: data/raw/hr_silent_attrition_engine.csv")
print("Rows:", len(df))
print("Attrition rate:", df["attrition_12m"].mean())
