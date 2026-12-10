import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

folder = os.path.dirname(os.path.abspath(__file__))
charts_dir = os.path.join(folder, "charts")
os.makedirs(charts_dir, exist_ok=True)

df = pd.read_csv(os.path.join(folder, "aqi_step8_outlier_flagged.csv"))
sns.set_theme(style="whitegrid")

print("=" * 80)
print("VIZ 08: MULTIVARIATE CORRELATION HEATMAPS, PAIRPLOTS & POLLUTANT IMPACT")
print("=" * 80)

# 1. Pearson vs Spearman Correlation Heatmaps (Lower Triangle Masked)
corr_cols = [
    "aqi_value",
    "accidents",
    "has_disease",
    "has_accident",
    "number_of_monitoring_stations",
    "pollutant_count",
    "month",
    "is_weekend"
]

fig, axes = plt.subplots(1, 2, figsize=(18, 7))
fig.suptitle("Multivariate Feature & Target Correlation Matrices", fontsize=16, fontweight="bold")

for idx, (method, title) in enumerate([("pearson", "Pearson Linear Correlation"), ("spearman", "Spearman Rank Correlation")]):
    corr = df[corr_cols].corr(method=method)
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, center=0, ax=axes[idx])
    axes[idx].set_title(title, fontweight="bold")

plt.tight_layout(rect=[0, 0, 1, 0.93])
out1 = os.path.join(charts_dir, "08a_correlation_heatmaps.png")
plt.savefig(out1, dpi=300)
plt.close()

# 2. Individual Pollutant Presence Impact on Mean AQI & Mean Accidents
pollutants = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3", "NH3"]
impact_rows = []
for p in pollutants:
    flag = f"has_{p.lower().replace('.', '_')}"
    sub = df[df[flag] == 1]
    impact_rows.append({
        "Pollutant": p,
        "Mean_AQI": sub["aqi_value"].mean(),
        "Mean_Accidents": sub["accidents"].mean(),
        "Disease_Rate_Pct": sub["has_disease"].mean() * 100
    })
impact_df = pd.DataFrame(impact_rows).sort_values(by="Mean_AQI", ascending=False)

fig, axes = plt.subplots(1, 3, figsize=(18, 5.5))
fig.suptitle("Impact of Individual Prominent Pollutants on All Target Outcomes", fontsize=15, fontweight="bold")

sns.barplot(data=impact_df, x="Pollutant", y="Mean_AQI", palette="OrRd_r", hue="Pollutant", legend=False, ax=axes[0])
axes[0].set_title("Mean AQI When Pollutant is Present", fontweight="bold")

sns.barplot(data=impact_df, x="Pollutant", y="Mean_Accidents", palette="PuRd_r", hue="Pollutant", legend=False, ax=axes[1])
axes[1].set_title("Mean Accidents When Pollutant is Present", fontweight="bold")

sns.barplot(data=impact_df, x="Pollutant", y="Disease_Rate_Pct", palette="YlGnBu_r", hue="Pollutant", legend=False, ax=axes[2])
axes[2].set_title("Disease Rate (%) When Pollutant is Present", fontweight="bold")

plt.tight_layout(rect=[0, 0, 1, 0.92])
out2 = os.path.join(charts_dir, "08b_pollutant_multi_target_impact.png")
plt.savefig(out2, dpi=300)
plt.close()

# 3. Multivariate PairPlot Colored by Balanced AQI Class
pair_cols = ["aqi_value", "accidents", "number_of_monitoring_stations", "pollutant_count", "balanced_aqi_class"]
pair_grid = sns.pairplot(
    df[pair_cols].sample(1500, random_state=42),
    hue="balanced_aqi_class",
    palette="Spectral_r",
    diag_kind="kde",
    plot_kws={"alpha": 0.5, "s": 20}
)
pair_grid.fig.suptitle("Multivariate PairPlot Across Numeric Variables & Targets", y=1.02, fontsize=14, fontweight="bold")
out3 = os.path.join(charts_dir, "08c_multivariate_pairplot.png")
pair_grid.savefig(out3, dpi=250)
plt.close()

print(f"[SAVED] {out1}")
print(f"[SAVED] {out2}")
print(f"[SAVED] {out3}")
