import os
import pandas as pd
import numpy as np

# ==============================================================================
# STEP 8: OUTLIER DETECTION (IQR & Z-SCORE) & DISTRIBUTION ANALYSIS
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step7_binned.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 8: OUTLIER DETECTION & DISTRIBUTION ANALYSIS")
print("=" * 80)

numeric_cols = [
    "aqi_value",
    "accidents",
    "number_of_monitoring_stations",
    "pollutant_count",
    "aqi_per_station"
]

print("\n--- 1. DISTRIBUTION SHAPE & CENTRAL TENDENCY METRICS ---")
dist_stats = []
for col in numeric_cols:
    s = df[col]
    dist_stats.append({
        "Column": col,
        "Mean": round(s.mean(), 2),
        "Median": round(s.median(), 2),
        "Mode": round(s.mode().iloc[0], 2),
        "Std_Dev": round(s.std(), 2),
        "Variance": round(s.var(), 2),
        "Min": round(s.min(), 2),
        "Max": round(s.max(), 2),
        "Skewness": round(s.skew(), 3),
        "Kurtosis": round(s.kurt(), 3)
    })

dist_df = pd.DataFrame(dist_stats)
print(dist_df.to_string(index=False))

print("\n--- 2. IQR OUTLIER DETECTION (1.5 * IQR RULE) ---")
iqr_records = []
for col in numeric_cols:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
    iqr_records.append({
        "Column": col,
        "Q1": round(Q1, 2),
        "Q3": round(Q3, 2),
        "IQR": round(IQR, 2),
        "Lower_Bound": round(lower_bound, 2),
        "Upper_Bound": round(upper_bound, 2),
        "Outlier_Count": len(outliers),
        "Outlier_Pct (%)": round((len(outliers) / len(df)) * 100, 2)
    })

iqr_df = pd.DataFrame(iqr_records)
print(iqr_df.to_string(index=False))

print("\n--- 3. Z-SCORE OUTLIER DETECTION (|Z| > 3.0) ---")
for col in numeric_cols:
    z_scores = (df[col] - df[col].mean()) / df[col].std()
    z_outliers = df[np.abs(z_scores) > 3.0]
    print(f"  {col:<32}: {len(z_outliers):>5} outliers ({round(len(z_outliers)/len(df)*100, 2)}%)")

df["is_aqi_iqr_outlier"] = (
    (df["aqi_value"] < (df["aqi_value"].quantile(0.25) - 1.5 * (df["aqi_value"].quantile(0.75) - df["aqi_value"].quantile(0.25)))) |
    (df["aqi_value"] > (df["aqi_value"].quantile(0.75) + 1.5 * (df["aqi_value"].quantile(0.75) - df["aqi_value"].quantile(0.25))))
).astype(int)

df["is_accident_iqr_outlier"] = (
    df["accidents"] > (df["accidents"].quantile(0.75) + 1.5 * (df["accidents"].quantile(0.75) - df["accidents"].quantile(0.25)))
).astype(int)

dist_df.to_csv(os.path.join(folder, "report_distribution_metrics.csv"), index=False)
iqr_df.to_csv(os.path.join(folder, "report_iqr_outliers.csv"), index=False)
df.to_csv(os.path.join(folder, "aqi_step8_outlier_flagged.csv"), index=False)

print("\n[SUCCESS] Outlier flags & distribution reports saved successfully!")
