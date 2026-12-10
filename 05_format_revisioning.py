import os
import pandas as pd

# ==============================================================================
# STEP 5: FORMAT REVISIONING & DATA TYPE STANDARDIZATION
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step4_imputed.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 5: FORMAT REVISIONING & DATA TYPE STANDARDIZATION")
print("=" * 80)

print("\n--- 1. ORIGINAL DATA TYPES ---")
print(df.dtypes)
print("Date column dtype before conversion:", df["date"].dtype)

print("\n--- 2. CONVERTING 'date' COLUMN TO DATETIME ---")
df["date"] = pd.to_datetime(
    df["date"],
    format="%d-%m-%Y",
    errors="coerce"
)

print("Date column dtype after conversion:", df["date"].dtype)

invalid_dates = df["date"].isnull().sum()
print("Invalid dates count after parsing:", invalid_dates)

if invalid_dates > 0:
    print("Dropping rows with unparseable dates...")
    df = df.dropna(subset=["date"]).reset_index(drop=True)

print("\n--- 3. STANDARDIZING NUMERIC DATA TYPES ---")
df["number_of_monitoring_stations"] = df["number_of_monitoring_stations"].round().astype("int64")
df["aqi_value"] = df["aqi_value"].astype("float64")
df["accidents"] = df["accidents"].astype("int64")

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
    df[col] = df[col].astype(str)

print("\n--- 4. REVISED DATA TYPES ---")
print(df.dtypes)

print("\n--- 5. SAMPLE CONVERTED DATES & NUMERIC FIELDS ---")
print(df[["date", "state", "area", "number_of_monitoring_stations", "aqi_value", "accidents"]].head(10))

print("\nDate Range Covered:")
print("  Earliest Date:", df["date"].min())
print("  Latest Date  :", df["date"].max())
print("  Total Span   :", (df["date"].max() - df["date"].min()).days, "days")

output_path = os.path.join(folder, "aqi_step5_formatted.csv")
df.to_csv(output_path, index=False)
print(f"\n[SUCCESS] Format-revised dataset saved to: {output_path}")
