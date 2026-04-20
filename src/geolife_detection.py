from src.detection import detect_wrong_way
from src.feature_engineering import add_heading
from src.geolife_loader import load_geolife_in_batches

import csv

print("🚀 Running dataset in batches (optimized)...\n")

batch_number = 1
total_results = 0

with open("data/results.csv", "w", newline="") as f:
    writer = None

    for df in load_geolife_in_batches(batch_size=20):  # 🔥 smaller batch = faster

        print(f"\n🔹 Processing batch {batch_number}...")

        df = add_heading(df)

        results = []

        for idx, row in df.iterrows():

            if idx % 100 == 0:
                print(f"Row {idx} in batch {batch_number}")

            try:
                vehicle_heading = row['heading']

                # ✅ SIMULATED ROAD DIRECTION (FAST + RELIABLE)
                road_heading = (vehicle_heading + 30) % 360

                violation, diff = detect_wrong_way(vehicle_heading, road_heading)

                results.append({
                    "vehicle_heading": vehicle_heading,
                    "road_heading": road_heading,
                    "angle_diff": diff,
                    "violation": violation
                })

            except Exception as e:
                print(f"⚠️ Error at row {idx}: {e}")
                continue

        # Save batch
        if results:
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=results[0].keys())
                writer.writeheader()

            writer.writerows(results)
            total_results += len(results)

        print(f"✅ Batch {batch_number} completed")
        batch_number += 1

print("\n🎉 DATASET CREATION DONE")
print("Total valid results:", total_results)