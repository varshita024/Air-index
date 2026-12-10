import os
import pandas as pd

# ==============================================================================
# STEP 10: COMPREHENSIVE MULTI-TARGET & INDEPENDENT VARIABLE ANALYSIS
# (Expands targetvarible.py from single target to all 6 dataset targets)
# ==============================================================================
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "aqi_step8_outlier_flagged.csv")

df = pd.read_csv(file_path)

print("=" * 80)
print("STEP 10: COMPREHENSIVE MULTI-TARGET AND INDEPENDENT VARIABLE ANALYSIS")
print("=" * 80)

target_catalog = [
    {
        "target_name": "aqi_value",
        "problem_type": "Continuous Regression",
        "dtype": str(df["aqi_value"].dtype),
        "description": "Continuous Air Quality Index recorded for an area (10 to 500)."
    },
    {
        "target_name": "accidents",
        "problem_type": "Count / Discrete Regression",
        "dtype": str(df["accidents"].dtype),
        "description": "Number of visibility/pollution-related accidents (0 to 15)."
    },
    {
        "target_name": "air_quality_status",
        "problem_type": "Multi-Class Classification (6 Imbalanced Classes)",
        "dtype": str(df["air_quality_status"].dtype),
        "description": "Official CPCB air quality category (Good to Severe)."
    },
    {
        "target_name": "balanced_aqi_class",
        "problem_type": "Multi-Class Classification (5 Balanced Classes)",
        "dtype": str(df["balanced_aqi_class"].dtype),
        "description": "Balanced AQI classification target (3,100 rows per class)."
    },
    {
        "target_name": "disease",
        "problem_type": "Multi-Class Classification (5 Classes)",
        "dtype": str(df["disease"].dtype),
        "description": "Health condition linked to air quality (Asthma, Bronchitis, COPD, IHD, No Disease)."
    },
    {
        "target_name": "reason",
        "problem_type": "Multi-Class Classification (16 Classes)",
        "dtype": str(df["reason"].dtype),
        "description": "Environmental/pollution cause behind accidents (Smog, Haze, Fog, etc.)."
    }
]

print("\n1. MULTI-TARGET VARIABLES CATALOG")
print("-" * 60)
for idx, t in enumerate(target_catalog, 1):
    print(f"Target {idx}: {t['target_name']}")
    print(f"  Problem Type : {t['problem_type']}")
    print(f"  Data Type    : {t['dtype']}")
    print(f"  Description  : {t['description']}\n")

print("2. NUMERIC TARGETS DETAILED STATISTICS (aqi_value & accidents)")
print("-" * 60)

for num_target in ["aqi_value", "accidents"]:
    print(f"\n>>> TARGET: {num_target.upper()} <<<")
    print("  Minimum   :", df[num_target].min())
    print("  25th Pct  :", df[num_target].quantile(0.25))
    print("  Median    :", df[num_target].median())
    print("  Mean      :", round(df[num_target].mean(), 2))
    print("  75th Pct  :", df[num_target].quantile(0.75))
    print("  Maximum   :", df[num_target].max())
    print("  Std Dev   :", round(df[num_target].std(), 2))
    print("  IQR       :", round(df[num_target].quantile(0.75) - df[num_target].quantile(0.25), 2))
    print("  Skewness  :", round(df[num_target].skew(), 3))
    print("  Full Describe:")
    print(df[num_target].describe())

print("\n3. CATEGORICAL TARGETS CLASS DISTRIBUTIONS")
print("-" * 60)

categorical_targets = [
    "air_quality_status",
    "balanced_aqi_class",
    "disease",
    "reason"
]

for cat_target in categorical_targets:
    print(f"\n>>> TARGET: {cat_target.upper()} (Classes: {df[cat_target].nunique()}) <<<")
    summary_table = pd.DataFrame({
        "Count": df[cat_target].value_counts(),
        "Percentage (%)": (df[cat_target].value_counts(normalize=True) * 100).round(2)
    })
    print(summary_table)

base_independent_variables = [
    "date",
    "state",
    "area",
    "number_of_monitoring_stations",
    "prominent_pollutants"
]

derived_independent_variables = [
    "year",
    "month",
    "month_name",
    "day",
    "day_of_week",
    "day_of_week_num",
    "quarter",
    "is_weekend",
    "season",
    "pollutant_count",
    "aqi_per_station"
]

print("\n4. INDEPENDENT VARIABLES INVENTORY")
print("-" * 60)
print("A. Base Independent Variables:")
for var in base_independent_variables:
    if var in df.columns:
        print(f"  - {var:<32} : {df[var].dtype}")

print("\nB. Engineered Independent Variables:")
for var in derived_independent_variables:
    if var in df.columns:
        print(f"  - {var:<32} : {df[var].dtype}")

print("\n5. ALL NUMERICAL VARIABLES IN DATASET")
print("-" * 60)
numerical_variables = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
for var in numerical_variables:
    print(" ", var)

print("\n6. ALL CATEGORICAL / OBJECT VARIABLES IN DATASET")
print("-" * 60)
categorical_variables = df.select_dtypes(include=["object", "category"]).columns.tolist()
for var in categorical_variables:
    print(" ", var)

print("\n7. PROJECT SUMMARY")
print("-" * 60)
print("Dataset Name          : Expanded Indian Air Quality, Health & Accident Dataset")
print("Total Clean Records   :", len(df))
print("Total Attributes      :", len(df.columns))
print("Regression Targets    : aqi_value (continuous), accidents (count)")
print("Classification Targets: air_quality_status, balanced_aqi_class, disease, reason")
print("Current Project Phase : Complete Exploratory Data Analysis (EDA)")
print("Next Phase            : Multi-Target Visualizations & Predictive Modeling")
print("\n[SUCCESS] Multi-Target Variable Analysis Completed!")
print("=" * 80)
