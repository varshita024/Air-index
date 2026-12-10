import os
import pandas as pd

# ==============================================================================
# STEP 6: DATA DERIVATION & FEATURE ENGINEERING
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step5_formatted.csv")

df = pd.read_csv(file_path)
df["date"] = pd.to_datetime(df["date"])

print("=" * 80)
print("STEP 6: DATA DERIVATION & FEATURE ENGINEERING")
print("=" * 80)

print("\n--- 1. EXTRACTING TEMPORAL FEATURES ---")
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["month_name"] = df["date"].dt.month_name()
df["day"] = df["date"].dt.day
df["day_of_week"] = df["date"].dt.day_name()
df["day_of_week_num"] = df["date"].dt.dayofweek
df["quarter"] = df["date"].dt.quarter
df["is_weekend"] = df["day_of_week_num"].isin([5, 6]).astype(int)

print("--- 2. DERIVING SEASONAL FEATURES ---")
def get_season(month):
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Summer"
    elif month in [6, 7, 8, 9]:
        return "Monsoon"
    else:
        return "Post-Monsoon"

df["season"] = df["month"].apply(get_season)

print("--- 3. DERIVING POLLUTANT COMPLEXITY & INDICATOR FLAGS ---")
df["pollutant_count"] = df["prominent_pollutants"].apply(
    lambda x: 0 if pd.isna(x) or x == "Unknown" else len(str(x).split(","))
)

for pollutant in ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3", "NH3"]:
    col_name = f"has_{pollutant.lower().replace('.', '_')}"
    df[col_name] = df["prominent_pollutants"].apply(
        lambda x: 1 if pollutant in [p.strip() for p in str(x).split(",")] else 0
    )

print("--- 4. DERIVING MULTI-TARGET INDICATORS & INTERACTION FEATURES ---")
df["has_disease"] = (df["disease"] != "No Disease").astype(int)
df["has_accident"] = (df["accidents"] > 0).astype(int)
df["aqi_per_station"] = (df["aqi_value"] / df["number_of_monitoring_stations"]).round(2)

print("\n--- 5. SAMPLE DERIVED TEMPORAL COLUMNS ---")
print(df[["date", "year", "month", "month_name", "day", "day_of_week", "season", "is_weekend"]].head(10))

print("\n--- 6. SAMPLE DERIVED POLLUTANT & TARGET INDICATORS ---")
print(df[["prominent_pollutants", "pollutant_count", "has_pm2_5", "has_pm10", "has_disease", "has_accident", "aqi_per_station"]].head(10))

print("\nNew dataset shape after derivation:", df.shape)

output_path = os.path.join(folder, "aqi_step6_derived.csv")
df.to_csv(output_path, index=False)
print(f"\n[SUCCESS] Derived dataset saved to: {output_path}")
