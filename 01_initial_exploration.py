import os
import pandas as pd
import numpy as np

# ==============================================================================
# STEP 1: INITIAL DATASET EXPLORATION & STRUCTURAL PROFILING
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 1: INITIAL DATASET EXPLORATION & STRUCTURAL PROFILING")
print("=" * 80)

# 1. Dataset Dimensions (Rows & Columns)
print("\n--- 1. DATASET SHAPE & DIMENSIONS ---")
print("Shape (Rows, Columns):", df.shape)
print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])
print("Total Cells:", df.size)

# 2. Column Names & Index Inspection
print("\n--- 2. COLUMN NAMES & DATA TYPES ---")
print("Column Names List:", df.columns.tolist())
for idx, col in enumerate(df.columns, 1):
    print(f"  {idx:02d}. {col:<32} | dtype: {df[col].dtype}")

# 3. Dataset Information (Memory Usage, Non-Null Counts)
print("\n--- 3. DATASET INFORMATION (df.info) ---")
df.info()

# 4. Missing Values Detailed Audit
print("\n--- 4. MISSING VALUES AUDIT ---")
missing_count = df.isnull().sum()
missing_pct = (df.isnull().sum() / len(df)) * 100
missing_table = pd.DataFrame({
    "Non_Null_Count": df.notnull().sum(),
    "Missing_Count": missing_count,
    "Missing_Percentage (%)": missing_pct.round(3)
})
print(missing_table)
print("Total Missing Cells Across Entire Dataset:", df.isnull().sum().sum())

# 5. Duplicate Records Inspection
print("\n--- 5. DUPLICATE RECORDS INSPECTION ---")
exact_dups = df.duplicated().sum()
print("Exact Duplicate Rows (all columns):", exact_dups)
if exact_dups > 0:
    print("Sample Duplicate Rows:")
    print(df[df.duplicated(keep=False)].head(6))

# 6. Statistical Summary (Numeric & Categorical)
print("\n--- 6A. NUMERIC STATISTICAL SUMMARY ---")
print(df.describe().T)

print("\n--- 6B. CATEGORICAL STATISTICAL SUMMARY ---")
print(df.describe(include=["object"]).T)

print("\n--- 6C. FULL COMBINED STATISTICAL SUMMARY ---")
print(df.describe(include="all"))

# 7. Unique Values & Cardinality Across All Categorical Columns
print("\n--- 7. UNIQUE VALUES & CARDINALITY ---")
categorical_cols = [
    "state",
    "area",
    "prominent_pollutants",
    "air_quality_status",
    "balanced_aqi_class",
    "disease",
    "reason"
]
for col in categorical_cols:
    if col in df.columns:
        print(f"  {col:<25}: {df[col].nunique(dropna=True)} unique non-null values | {df[col].isnull().sum()} nulls")

# 8. First Five & Last Five Records
print("\n--- 8A. FIRST FIVE RECORDS (df.head) ---")
print(df.head())

print("\n--- 8B. LAST FIVE RECORDS (df.tail) ---")
print(df.tail())

print("\n--- 8C. RANDOM SAMPLE OF FIVE RECORDS (df.sample) ---")
print(df.sample(5, random_state=42))

print("\n[SUCCESS] Step 1 Initial Exploration Completed!")
