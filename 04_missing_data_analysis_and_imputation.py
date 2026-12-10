import os
import pandas as pd
import numpy as np

# ==============================================================================
# STEP 4: MISSING DATA ANALYSIS & DOMAIN-AWARE IMPUTATION
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step3_clean_text.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 4: MISSING DATA ANALYSIS & DOMAIN-AWARE IMPUTATION")
print("=" * 80)

# 1. Count Missing Values in Each Column
print("\n--- 1. MISSING VALUES IN EACH COLUMN (BEFORE IMPUTATION) ---")
print(df.isnull().sum())

# 2. Calculate Percentage of Missing Values
print("\n--- 2. PERCENTAGE OF MISSING VALUES ---")
missing_pct = (df.isnull().sum() / len(df)) * 100
print(missing_pct.round(4))

# 3. Calculate Total Missing Values
total_missing = df.isnull().sum().sum()
print("\nTotal missing values across dataset:", total_missing)

if total_missing == 0:
    print("The dataset contains no missing values.")
else:
    print(f"The dataset contains {total_missing} missing values across {(df.isnull().sum() > 0).sum()} columns.")

# 4. Inspect Rows Containing Missing Values
rows_with_missing = df[df.isnull().any(axis=1)]
print(f"Number of rows with at least one missing value: {len(rows_with_missing)}")
print("\nSample rows with missing values:")
print(rows_with_missing.head(10))

# 5. Domain-Aware Imputation Strategy
print("\n--- 3. APPLYING DOMAIN-AWARE IMPUTATION ---")

df["aqi_value"] = df["aqi_value"].fillna(
    df.groupby("air_quality_status")["aqi_value"].transform("median")
)
df["aqi_value"] = df["aqi_value"].fillna(df["aqi_value"].median())
print("  [OK] 'aqi_value' imputed using air_quality_status group median.")

df["number_of_monitoring_stations"] = df["number_of_monitoring_stations"].fillna(
    df.groupby("area")["number_of_monitoring_stations"].transform("median")
)
df["number_of_monitoring_stations"] = df["number_of_monitoring_stations"].fillna(
    df.groupby("state")["number_of_monitoring_stations"].transform("median")
)
df["number_of_monitoring_stations"] = df["number_of_monitoring_stations"].fillna(
    df["number_of_monitoring_stations"].median()
)
print("  [OK] 'number_of_monitoring_stations' imputed using hierarchical geographic median.")

df["prominent_pollutants"] = df["prominent_pollutants"].fillna(
    df.groupby("state")["prominent_pollutants"].transform(
        lambda x: x.mode().iloc[0] if not x.mode().empty else np.nan
    )
)
df["prominent_pollutants"] = df["prominent_pollutants"].fillna(
    df["prominent_pollutants"].mode()[0]
)
print("  [OK] 'prominent_pollutants' imputed using state mode.")

area_state_map = (
    df.dropna(subset=["area", "state"])
    .drop_duplicates(subset=["area"])
    .set_index("area")["state"]
)
df["state"] = df["state"].fillna(df["area"].map(area_state_map)).fillna("Unknown")
print("  [OK] 'state' imputed via area-to-state lookup map.")

df["area"] = df["area"].fillna("Unknown")
print("  [OK] 'area' missing values filled with 'Unknown'.")

df["date"] = df["date"].ffill().bfill()
print("  [OK] 'date' missing values filled via forward/backward fill.")

df["accidents"] = df["accidents"].fillna(0)

# 6. Verify Zero Remaining Missing Values
print("\n--- 4. MISSING VALUES VERIFICATION (AFTER IMPUTATION) ---")
print(df.isnull().sum())
print("Total missing values remaining:", df.isnull().sum().sum())

# 7. Save Imputed Dataset
output_path = os.path.join(folder, "aqi_step4_imputed.csv")
df.to_csv(output_path, index=False)
print(f"\n[SUCCESS] Imputed dataset saved to: {output_path}")
