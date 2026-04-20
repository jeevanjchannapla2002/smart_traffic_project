import os
import pandas as pd

# =========================
# 🔹 FAST MODE (for UI/testing)
# =========================
def load_geolife_sample(base_path="data/raw/geolife/Data"):
    all_data = []

    MAX_FILES = 200
    MAX_ROWS_PER_FILE = 10

    file_count = 0

    for root, dirs, files in os.walk(base_path):
        for file in files:
            if file.endswith(".plt"):

                if file_count >= MAX_FILES:
                    break

                file_path = os.path.join(root, file)
                file_count += 1

                if file_count % 50 == 0:
                    print(f"Processed {file_count} files...")

                try:
                    df = pd.read_csv(
                        file_path,
                        skiprows=6,
                        header=None,
                        names=["lat", "lon", "unused", "alt", "date", "time"]
                    )

                    df = df[["lat", "lon"]]
                    all_data.append(df.head(MAX_ROWS_PER_FILE))

                except:
                    continue

        if file_count >= MAX_FILES:
            break

    print(f"\n✅ Fast Mode processed: {file_count} files")

    if not all_data:
        return pd.DataFrame()

    df_final = pd.concat(all_data, ignore_index=True)

    os.makedirs("data/processed", exist_ok=True)
    df_final.to_csv("data/processed/geolife_sample.csv", index=False)

    return df_final


# =========================
# 🔹 FULL DATASET (BATCH MODE)
# =========================
def load_geolife_in_batches(base_path="data/raw/geolife/Data", batch_size=100):
    batch = []
    file_count = 0

    for root, dirs, files in os.walk(base_path):
        for file in files:
            if file.endswith(".plt"):
                file_path = os.path.join(root, file)

                try:
                    df = pd.read_csv(
                        file_path,
                        skiprows=6,
                        header=None,
                        names=["lat", "lon", "unused", "alt", "date", "time"]
                    )

                    df = df[["lat", "lon"]]
                    batch.append(df)

                    file_count += 1

                    if file_count % 100 == 0:
                        print(f"Processed {file_count} files...")

                    if len(batch) >= batch_size:
                        yield pd.concat(batch, ignore_index=True)
                        batch = []

                except:
                    continue

    if batch:
        yield pd.concat(batch, ignore_index=True)

    print(f"\n🎉 Full dataset processed: {file_count} files")