import os
import pandas as pd

# ==============================================================================
# STEP 9: MULTI-DIMENSIONAL & MULTI-TARGET DATA AGGREGATION
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step8_outlier_flagged.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 9: MULTI-DIMENSIONAL & MULTI-TARGET DATA AGGREGATION")
print("=" * 80)

state_avg_aqi = df.groupby("state")["aqi_value"].mean().sort_values(ascending=False)
print("\n--- 1A. AVERAGE AQI BY STATE (DESCENDING) ---")
print(state_avg_aqi.round(2))

state_summary = df.groupby("state").agg(
    record_count=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    median_aqi=("aqi_value", "median"),
    min_aqi=("aqi_value", "min"),
    max_aqi=("aqi_value", "max"),
    std_aqi=("aqi_value", "std"),
    total_accidents=("accidents", "sum"),
    mean_accidents=("accidents", "mean"),
    disease_case_days=("has_disease", "sum"),
    disease_rate_pct=("has_disease", lambda x: x.mean() * 100)
).sort_values(by="mean_aqi", ascending=False).round(2)

print("\n--- 1B. STATE-WISE MULTI-TARGET SUMMARY ---")
print(state_summary)

area_summary = df.groupby(["state", "area"]).agg(
    record_count=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    median_aqi=("aqi_value", "median"),
    min_aqi=("aqi_value", "min"),
    max_aqi=("aqi_value", "max"),
    total_accidents=("accidents", "sum"),
    disease_case_days=("has_disease", "sum")
).sort_values(by="mean_aqi", ascending=False).round(2)

print("\n--- 2. TOP 20 AREAS WITH HIGHEST AVERAGE AQI ---")
print(area_summary.head(20))

category_distribution = df["aqi_category"].value_counts()
print("\n--- 3A. AQI CATEGORY DISTRIBUTION ---")
print(category_distribution)

balanced_distribution = df["balanced_aqi_class"].value_counts()
print("\n--- 3B. BALANCED AQI CLASS DISTRIBUTION ---")
print(balanced_distribution)

disease_summary = df.groupby("disease").agg(
    record_count=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    median_aqi=("aqi_value", "median"),
    min_aqi=("aqi_value", "min"),
    max_aqi=("aqi_value", "max"),
    total_accidents=("accidents", "sum"),
    mean_accidents=("accidents", "mean")
).sort_values(by="mean_aqi", ascending=False).round(2)

print("\n--- 4. DISEASE-WISE MULTI-TARGET SUMMARY ---")
print(disease_summary)

reason_summary = df.groupby("reason").agg(
    incident_days=("accidents", "count"),
    total_accidents=("accidents", "sum"),
    mean_accidents=("accidents", "mean"),
    max_accidents=("accidents", "max"),
    mean_aqi=("aqi_value", "mean")
).sort_values(by="total_accidents", ascending=False).round(2)

print("\n--- 5. ACCIDENT REASON SUMMARY ---")
print(reason_summary)

month_order = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]
monthly_summary = df.groupby("month_name").agg(
    record_count=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    median_aqi=("aqi_value", "median"),
    total_accidents=("accidents", "sum"),
    mean_accidents=("accidents", "mean"),
    disease_case_days=("has_disease", "sum")
).reindex(month_order).round(2)

print("\n--- 6. MONTHLY MULTI-TARGET SUMMARY ---")
print(monthly_summary)

seasonal_summary = df.groupby("season").agg(
    record_count=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    total_accidents=("accidents", "sum"),
    mean_accidents=("accidents", "mean"),
    disease_case_days=("has_disease", "sum")
).sort_values(by="mean_aqi", ascending=False).round(2)

print("\n--- 7. SEASONAL MULTI-TARGET SUMMARY ---")
print(seasonal_summary)

yearly_summary = df.groupby("year").agg(
    record_count=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    min_aqi=("aqi_value", "min"),
    max_aqi=("aqi_value", "max"),
    total_accidents=("accidents", "sum"),
    disease_case_days=("has_disease", "sum")
).round(2)

print("\n--- 8. YEAR-WISE MULTI-TARGET SUMMARY ---")
print(yearly_summary)

pollutant_frequency = df.groupby("prominent_pollutants").agg(
    frequency=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    mean_accidents=("accidents", "mean")
).sort_values(by="frequency", ascending=False).round(2)

print("\n--- 9. TOP 20 PROMINENT POLLUTANTS FREQUENCY & IMPACT ---")
print(pollutant_frequency.head(20))

print("\n--- 10. OVERALL DATASET TARGET STATISTICS ---")
print("Mean AQI:", round(df["aqi_value"].mean(), 2))
print("Median AQI:", df["aqi_value"].median())
print("Std Dev AQI:", round(df["aqi_value"].std(), 2))
print("Min AQI:", df["aqi_value"].min())
print("Max AQI:", df["aqi_value"].max())
print("Total Accidents Recorded:", df["accidents"].sum())
print("Mean Accidents per Record:", round(df["accidents"].mean(), 2))
print("Total Disease Case Days:", df["has_disease"].sum())

state_summary.to_csv(os.path.join(folder, "agg_state_summary.csv"))
area_summary.to_csv(os.path.join(folder, "agg_area_summary.csv"))
disease_summary.to_csv(os.path.join(folder, "agg_disease_summary.csv"))
reason_summary.to_csv(os.path.join(folder, "agg_reason_summary.csv"))
monthly_summary.to_csv(os.path.join(folder, "agg_monthly_summary.csv"))
seasonal_summary.to_csv(os.path.join(folder, "agg_seasonal_summary.csv"))
yearly_summary.to_csv(os.path.join(folder, "agg_yearly_summary.csv"))
pollutant_frequency.to_csv(os.path.join(folder, "agg_pollutant_frequency.csv"))
category_distribution.to_csv(os.path.join(folder, "agg_aqi_category_distribution.csv"))

print("\n[SUCCESS] All 9 aggregation summary CSV files saved successfully!")
