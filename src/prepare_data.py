import pandas as pd

print("Loading large dataset...")

df = pd.read_csv("data/results.csv")

print("Total rows:", len(df))

# ✅ Take sample (VERY IMPORTANT)
df_sample = df.sample(n=100000, random_state=42)

# Save
df_sample.to_csv("data/sample.csv", index=False)

print("✅ Sample dataset created")
print("Sample size:", len(df_sample))