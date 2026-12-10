import os
import subprocess
import sys

folder = os.path.dirname(os.path.abspath(__file__))

scripts = [
    "viz_01_univariate_numeric_targets.py",
    "viz_02_univariate_categorical_targets.py",
    "viz_03_bivariate_continuous_vs_categorical.py",
    "viz_04_bivariate_numeric_relationships.py",
    "viz_05_categorical_cross_target_heatmaps.py",
    "viz_06_time_series_and_seasonal_trends.py",
    "viz_07_geospatial_state_and_city_analysis.py",
    "viz_08_multivariate_correlation_and_pairplots.py"
]

print("=" * 80)
print("GENERATING ALL SYLLABUS DATA VISUALIZATION CHARTS (8 MODULES)")
print("=" * 80)

for s in scripts:
    print(f"\n>>> RUNNING: {s} <<<")
    res = subprocess.run([sys.executable, os.path.join(folder, s)], cwd=folder)
    if res.returncode != 0:
        print(f"[ERROR] Failed on {s}")
        sys.exit(res.returncode)

print("\n" + "=" * 80)
print("ALL 15 HIGH-RESOLUTION CHARTS SAVED IN THE 'charts/' FOLDER!")
print("=" * 80)
