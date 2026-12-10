import os
import pandas as pd

# ==============================================================================
# STEP 2: DATA DEDUPLICATION & COMPLETELY EMPTY COLUMN REMOVAL
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 2: DATA DEDUPLICATION & EMPTY COLUMN REMOVAL")
print("=" * 80)

# 1. Inspect Initial Columns & Empty Columns
print("\n--- 1. CHECKING FOR COMPLETELY EMPTY COLUMNS ---")
print("Number of columns before check:", len(df.columns))
print("Column names before check:", df.columns.tolist())

empty_cols = [col for col in df.columns if df[col].isnull().all()]
print("Completely empty columns detected:", empty_cols)

# Remove completely empty columns (axis=1, how='all')
df = df.dropna(axis=1, how="all")

print("\n--- AFTER REMOVING EMPTY COLUMNS ---")
print("Dataset shape:", df.shape)
print("Remaining columns:", df.columns.tolist())

# 2. Count Duplicate Rows
print("\n--- 2. EXACT DUPLICATE ROW DETECTION ---")
duplicate_count = df.duplicated().sum()
print("Number of exact duplicate rows:", duplicate_count)
print("Percentage of dataset that is duplicated:", round((duplicate_count / len(df)) * 100, 3), "%")

# 3. Inspect Sample Duplicate Rows Before Removal
if duplicate_count > 0:
    print("\nSample duplicated records (showing first 6 matches):")
    print(df[df.duplicated(keep=False)].sort_values(by=["date", "state", "area"]).head(6))

# 4. Remove Duplicate Rows
df_cleaned = df.drop_duplicates(keep="first").reset_index(drop=True)

# 5. Verify Deduplication Results
print("\n--- 3. POST-DEDUPLICATION VERIFICATION ---")
print("Original dataset shape:", df.shape)
print("Dataset shape after removing duplicates:", df_cleaned.shape)
print("Total rows removed:", len(df) - len(df_cleaned))
print("Remaining duplicate rows:", df_cleaned.duplicated().sum())

# 6. Check Partial Duplicates (Same Date + State + Area)
partial_dups = df_cleaned.duplicated(subset=["date", "state", "area"]).sum()
print("Records sharing identical (date, state, area):", partial_dups)

# 7. Save Deduplicated Dataset
output_path = os.path.join(folder, "aqi_step2_dedup.csv")
df_cleaned.to_csv(output_path, index=False)
print(f"\n[SUCCESS] Deduplicated dataset saved to: {output_path}")
