import os
import pandas as pd

# ==============================================================================
# STEP 7: DISCRETIZATION AND BINNING
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step6_derived.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 7: DISCRETIZATION AND BINNING")
print("=" * 80)

print("\n--- 1. AQI VALUE BINNING (CPCB STANDARDS) ---")
print("Minimum AQI:", df["aqi_value"].min())
print("Maximum AQI:", df["aqi_value"].max())

aqi_bins = [0, 50, 100, 200, 300, 400, 500]
aqi_labels = [
    "Good",
    "Satisfactory",
    "Moderately Polluted",
    "Poor",
    "Very Poor",
    "Severe"
]

df["aqi_category"] = pd.cut(
    df["aqi_value"],
    bins=aqi_bins,
    labels=aqi_labels,
    include_lowest=True
)

print("\nSample AQI values with binned categories:")
print(df[["aqi_value", "air_quality_status", "aqi_category"]].head(15))

print("\nAQI Category Distribution:")
print(df["aqi_category"].value_counts().sort_index())

print("\n--- 2. AQI QUARTILE BINNING (EQUAL-FREQUENCY pd.qcut) ---")
df["aqi_quartile"] = pd.qcut(
    df["aqi_value"],
    q=4,
    labels=["Q1 (Lowest 25%)", "Q2 (25%-50%)", "Q3 (50%-75%)", "Q4 (Top 25%)"]
)
print(df["aqi_quartile"].value_counts().sort_index())

print("\n--- 3. ACCIDENTS COUNT BINNING (SEVERITY LEVELS) ---")
print("Minimum Accidents:", df["accidents"].min())
print("Maximum Accidents:", df["accidents"].max())

accident_bins = [-1, 0, 3, 7, 15]
accident_labels = [
    "Zero Accidents (0)",
    "Low Severity (1-3)",
    "Moderate Severity (4-7)",
    "High Severity (8-15)"
]

df["accident_severity"] = pd.cut(
    df["accidents"],
    bins=accident_bins,
    labels=accident_labels,
    include_lowest=True
)
print(df["accident_severity"].value_counts().sort_index())

print("\n--- 4. MONITORING STATIONS COVERAGE BINNING ---")
station_bins = [0, 1, 5, 50]
station_labels = [
    "Single Station (1)",
    "Moderate Network (2-5)",
    "Dense Network (>5)"
]

df["station_coverage_tier"] = pd.cut(
    df["number_of_monitoring_stations"],
    bins=station_bins,
    labels=station_labels,
    include_lowest=True
)
print(df["station_coverage_tier"].value_counts().sort_index())

output_path = os.path.join(folder, "aqi_step7_binned.csv")
df.to_csv(output_path, index=False)
print(f"\n[SUCCESS] Discretized & binned dataset saved to: {output_path}")
