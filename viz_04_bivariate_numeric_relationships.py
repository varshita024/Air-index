import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

folder = os.path.dirname(os.path.abspath(__file__))
charts_dir = os.path.join(folder, "charts")
os.makedirs(charts_dir, exist_ok=True)

df = pd.read_csv(os.path.join(folder, "aqi_step8_outlier_flagged.csv"))
sns.set_theme(style="whitegrid")

print("=" * 80)
print("VIZ 04: BIVARIATE NUMERIC RELATIONSHIPS (AQI vs ACCIDENTS & STATIONS)")
print("=" * 80)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle("Bivariate Numeric Relationships Across Target Variables", fontsize=16, fontweight="bold")

# 1. Scatter + OLS Regression Line: AQI Value vs Accidents
sns.regplot(
    data=df.sample(3000, random_state=42),
    x="aqi_value",
    y="accidents",
    scatter_kws={"alpha": 0.25, "s": 18, "color": "#2980b9"},
    line_kws={"color": "#e74c3c", "linewidth": 2.5},
    ax=axes[0, 0]
)
axes[0, 0].set_title("AQI Value vs. Number of Accidents (Scatter + OLS Trend)", fontweight="bold")
axes[0, 0].set_xlabel("AQI Value")
axes[0, 0].set_ylabel("Number of Accidents")

# 2. Binned AQI Category vs Mean Accidents (Line + Error Bar)
aqi_order = ["Good", "Satisfactory", "Moderately Polluted", "Poor", "Very Poor", "Severe"]
sns.pointplot(
    data=df,
    x="aqi_category",
    y="accidents",
    order=aqi_order,
    color="#c0392b",
    markers="o",
    linestyles="-",
    ax=axes[0, 1]
)
axes[0, 1].set_title("Mean Accidents Escalation Across CPCB AQI Categories", fontweight="bold")
axes[0, 1].set_xlabel("CPCB AQI Category")
axes[0, 1].set_ylabel("Mean Accidents")
axes[0, 1].tick_params(axis="x", rotation=20)

# 3. Hexbin Density Plot: AQI Value vs Accidents (All 15,232 records)
hb = axes[1, 0].hexbin(df["aqi_value"], df["accidents"], gridsize=25, cmap="YlGnBu", mincnt=1)
fig.colorbar(hb, ax=axes[1, 0], label="Record Density")
axes[1, 0].set_title("2D Hexbin Density: AQI Value vs. Accidents", fontweight="bold")
axes[1, 0].set_xlabel("AQI Value")
axes[1, 0].set_ylabel("Number of Accidents")

# 4. Monitoring Stations vs AQI Value Colored by Balanced AQI Class
sns.scatterplot(
    data=df.sample(3000, random_state=42),
    x="number_of_monitoring_stations",
    y="aqi_value",
    hue="balanced_aqi_class",
    alpha=0.55,
    palette="Spectral_r",
    ax=axes[1, 1]
)
axes[1, 1].set_title("Monitoring Stations vs. AQI Value by Balanced Class", fontweight="bold")
axes[1, 1].set_xlabel("Number of Monitoring Stations")
axes[1, 1].set_ylabel("AQI Value")
axes[1, 1].legend(title="Balanced Class", bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout(rect=[0, 0, 1, 0.95])
out1 = os.path.join(charts_dir, "04_bivariate_numeric_relationships.png")
plt.savefig(out1, dpi=300)
plt.close()

print(f"[SAVED] {out1}")
