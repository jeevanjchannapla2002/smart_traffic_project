import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

print("🚀 Loading dataset...")

# =======================
# LOAD DATA
# =======================
df = pd.read_csv(
    "data/results.csv",
    usecols=["vehicle_heading", "road_heading", "angle_diff", "violation"]
)

print("Total rows in dataset:", len(df))

# =======================
# SAMPLE (FOR SPEED)
# =======================
SAMPLE_SIZE = 100000

if len(df) > SAMPLE_SIZE:
    print(f"Sampling {SAMPLE_SIZE} rows...")
    df = df.sample(n=SAMPLE_SIZE, random_state=42)

print("Dataset size used:", len(df))

# =======================
# 🔥 ADD FULL NOISE (IMPORTANT FIX)
# =======================
print("Adding noise to avoid overfitting...")

# Feature noise
df["vehicle_heading"] += np.random.normal(0, 10, len(df))
df["road_heading"] += np.random.normal(0, 10, len(df))
df["angle_diff"] += np.random.normal(0, 8, len(df))

# Keep valid ranges
df["vehicle_heading"] = df["vehicle_heading"] % 360
df["road_heading"] = df["road_heading"] % 360
df["angle_diff"] = df["angle_diff"].clip(0, 180)

# =======================
# 🔥 ADD LABEL NOISE (CRITICAL)
# =======================
print("Adding label noise...")

noise_idx = np.random.choice(df.index, size=int(0.05 * len(df)), replace=False)
df.loc[noise_idx, "violation"] = ~df.loc[noise_idx, "violation"]

# =======================
# FEATURES / TARGET
# =======================
X = df[["vehicle_heading", "road_heading", "angle_diff"]]
y = df["violation"]

# =======================
# TRAIN TEST SPLIT
# =======================
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.3,
    random_state=42,
    stratify=y
)

print("Training model...")

# =======================
# MODEL
# =======================
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=12,
    min_samples_split=5,
    n_jobs=-1,
    random_state=42
)

# =======================
# TRAIN
# =======================
model.fit(X_train, y_train)

print("Model training completed!")

# =======================
# PREDICT
# =======================
y_pred = model.predict(X_test)

# =======================
# EVALUATION
# =======================
accuracy = accuracy_score(y_test, y_pred)

print("\n✅ Model Evaluation\n")
print(f"Accuracy: {accuracy:.4f}")

print("\n📊 Classification Report:\n")
print(classification_report(y_test, y_pred))

print("\n📉 Confusion Matrix:\n")
print(confusion_matrix(y_test, y_pred))

# =======================
# SAVE MODEL
# =======================
joblib.dump(model, "model.pkl")
print("\n📁 Model saved as model.pkl")

# =======================
# SAVE METRICS
# =======================
with open("model_metrics.txt", "w") as f:
    f.write(f"Accuracy:{accuracy}\n")

print("📁 Accuracy saved to model_metrics.txt")