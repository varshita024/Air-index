import os
import pandas as pd

# ==============================================================================
# STEP 3: TEXT CLEANING, WHITESPACE REMOVAL & VALUE REPLACEMENT
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step2_dedup.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 3: TEXT CLEANING, WHITESPACE REMOVAL & VALUE REPLACEMENT")
print("=" * 80)

# 1. Inspect Unique Values in All Categorical Columns BEFORE Cleaning
categorical_columns = [
    "state",
    "area",
    "prominent_pollutants",
    "air_quality_status",
    "balanced_aqi_class",
    "disease",
    "reason"
]

print("\n--- 1. CATEGORICAL VALUE COUNTS BEFORE CLEANING ---")
for col in categorical_columns:
    if col in df.columns:
        print(f"\n--- {col.upper()} ---")
        print("Number of unique values:", df[col].nunique(dropna=False))
        print(df[col].value_counts(dropna=False).head(20))

# 2. Identify All Text Columns & Remove Leading/Trailing & Extra Spaces
print("\n--- 2. REMOVING UNWANTED LEADING/TRAILING & EXTRA SPACES ---")
text_columns = df.select_dtypes(include=["object"]).columns.tolist()
print("Detected text columns:", text_columns)

for col in text_columns:
    df[col] = df[col].replace(r"^\s+|\s+$", "", regex=True)
    df[col] = df[col].replace(r"\s+", " ", regex=True)

if "prominent_pollutants" in df.columns:
    df["prominent_pollutants"] = df["prominent_pollutants"].replace(r"\s*,\s*", ",", regex=True)

print("Unwanted spaces removed successfully across all text columns!")

# 3. Structural Value Replacement for 'disease' and 'reason'
print("\n--- 3. STRUCTURAL VALUE REPLACEMENT (DOMAIN-SPECIFIC NaNs) ---")
print("Disease nulls by air_quality_status:")
print(df[df["disease"].isnull()]["air_quality_status"].value_counts())

print("\nReason nulls by (accidents > 0):")
print((df[df["reason"].isnull()]["accidents"] > 0).value_counts())

df["disease"] = df["disease"].fillna("No Disease")
df["reason"] = df["reason"].fillna("No Accident")

print("\nReplaced structural NaNs:")
print("  - disease NaN -> 'No Disease' (occurs exclusively in Good/Satisfactory air quality)")
print("  - reason NaN  -> 'No Accident' (occurs exclusively when accidents == 0)")

# 4. Display Unique Values After Replacement
print("\n--- 4. UNIQUE VALUES AFTER CLEANING & REPLACEMENT ---")
for col in text_columns:
    print(f"\n{col} (Total Unique: {df[col].nunique()}):")
    print(df[col].unique()[:20])

# 5. Save Updated Dataset
output_path = os.path.join(folder, "aqi_step3_clean_text.csv")
df.to_csv(output_path, index=False)
print(f"\n[SUCCESS] Text-cleaned dataset saved to: {output_path}")
