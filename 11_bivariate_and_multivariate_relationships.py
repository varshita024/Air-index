import os
import pandas as pd
import numpy as np

# ==============================================================================
# STEP 11: BIVARIATE, MULTIVARIATE & CROSS-TARGET RELATIONSHIP ANALYSIS
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step8_outlier_flagged.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 11: BIVARIATE, MULTIVARIATE & CROSS-TARGET RELATIONSHIPS")
print("=" * 80)

numeric_features = [
    "number_of_monitoring_stations",
    "pollutant_count",
    "year",
    "month",
    "day",
    "is_weekend",
    "aqi_value",
    "accidents",
    "has_disease",
    "has_accident"
]

pearson_corr = df[numeric_features].corr(method="pearson").round(3)
spearman_corr = df[numeric_features].corr(method="spearman").round(3)

print("\n--- 1A. PEARSON CORRELATION WITH TARGETS ---")
print(pearson_corr[["aqi_value", "accidents", "has_disease", "has_accident"]])

print("\n--- 1B. SPEARMAN RANK CORRELATION WITH TARGETS ---")
print(spearman_corr[["aqi_value", "accidents", "has_disease", "has_accident"]])

print("\n--- 2. CROSS-TABULATION: AIR QUALITY STATUS vs. DISEASE ---")
ct_status_disease = pd.crosstab(df["air_quality_status"], df["disease"], margins=True)
print(ct_status_disease)

print("\n--- 3. CROSS-TABULATION: BALANCED AQI CLASS vs. DISEASE ---")
ct_balanced_disease = pd.crosstab(df["balanced_aqi_class"], df["disease"], margins=True)
print(ct_balanced_disease)

print("\n--- 4. CROSS-TABULATION: BALANCED AQI CLASS vs. ACCIDENT SEVERITY ---")
ct_aqi_accidents = pd.crosstab(df["balanced_aqi_class"], df["accident_severity"], margins=True)
print(ct_aqi_accidents)

print("\n--- 5. CROSS-TABULATION: SEASON vs. ACCIDENT REASON ---")
ct_season_reason = pd.crosstab(df["reason"], df["season"], margins=True)
print(ct_season_reason)

print("\n--- 6. PIVOT TABLE: SEASON x BALANCED AQI CLASS (MEAN ACCIDENTS) ---")
pivot_season_aqi = pd.pivot_table(
    df,
    values="accidents",
    index="season",
    columns="balanced_aqi_class",
    aggfunc="mean"
).round(2)
print(pivot_season_aqi)

print("\n--- 7. INDIVIDUAL POLLUTANT PRESENCE IMPACT ON TARGETS ---")
pollutant_flags = ["has_pm2_5", "has_pm10", "has_no2", "has_so2", "has_co", "has_o3", "has_nh3"]
pollutant_impact_rows = []
for flag in pollutant_flags:
    present = df[df[flag] == 1]
    absent = df[df[flag] == 0]
    pollutant_impact_rows.append({
        "Pollutant": flag.replace("has_", "").upper(),
        "Days_Present": len(present),
        "Mean_AQI_Present": round(present["aqi_value"].mean(), 2),
        "Mean_AQI_Absent": round(absent["aqi_value"].mean(), 2),
        "Mean_Accidents_Present": round(present["accidents"].mean(), 2),
        "Disease_Rate_Present (%)": round(present["has_disease"].mean() * 100, 2)
    })

pollutant_impact_df = pd.DataFrame(pollutant_impact_rows).sort_values(by="Mean_AQI_Present", ascending=False)
print(pollutant_impact_df.to_string(index=False))

print("\n--- 8. LEAKAGE-FREE FEATURE MATRIX (X) & MULTI-TARGET DICTIONARY (Y) ---")
base_X_cols = [
    "state",
    "area",
    "number_of_monitoring_stations",
    "prominent_pollutants",
    "pollutant_count",
    "has_pm2_5",
    "has_pm10",
    "has_no2",
    "has_so2",
    "has_co",
    "has_o3",
    "has_nh3",
    "year",
    "month",
    "day",
    "day_of_week_num",
    "quarter",
    "is_weekend",
    "season"
]

X_clean = df[base_X_cols]
Y_targets = {
    "aqi_value": df["aqi_value"],
    "accidents": df["accidents"],
    "air_quality_status": df["air_quality_status"],
    "balanced_aqi_class": df["balanced_aqi_class"],
    "disease": df["disease"],
    "reason": df["reason"]
}

print("Leakage-Free Feature Matrix X shape:", X_clean.shape)
for target_name, target_series in Y_targets.items():
    print(f"  Target Y['{target_name:<20}'] -> shape: {target_series.shape} | dtype: {target_series.dtype}")

pearson_corr.to_csv(os.path.join(folder, "rel_pearson_correlation.csv"))
spearman_corr.to_csv(os.path.join(folder, "rel_spearman_correlation.csv"))
ct_status_disease.to_csv(os.path.join(folder, "rel_crosstab_status_disease.csv"))
ct_season_reason.to_csv(os.path.join(folder, "rel_crosstab_season_reason.csv"))
pollutant_impact_df.to_csv(os.path.join(folder, "rel_pollutant_impact.csv"), index=False)

print("\n[SUCCESS] All Bivariate & Multivariate Relationship Reports Saved!")
