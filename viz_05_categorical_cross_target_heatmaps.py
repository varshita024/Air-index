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
print("VIZ 05: CATEGORICAL CROSS-TARGET CONTINGENCY HEATMAPS & STACKED BARS")
print("=" * 80)

fig, axes = plt.subplots(2, 2, figsize=(18, 13))
fig.suptitle("Multi-Target Cross-Tabulation Heatmaps & Stacked Proportions", fontsize=16, fontweight="bold")

# 1. Heatmap: Balanced AQI Class vs Accident Severity
aqi_bal_order = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor/Severe"]
sev_order = ["Zero Accidents (0)", "Low Severity (1-3)", "Moderate Severity (4-7)", "High Severity (8-15)"]

ct1 = pd.crosstab(df["balanced_aqi_class"], df["accident_severity"]).reindex(index=aqi_bal_order, columns=sev_order)
sns.heatmap(ct1, annot=True, fmt="d", cmap="YlOrRd", cbar=True, ax=axes[0, 0])
axes[0, 0].set_title("Contingency Heatmap: Balanced AQI Class vs. Accident Severity", fontweight="bold")
axes[0, 0].set_ylabel("Balanced AQI Class")
axes[0, 0].set_xlabel("Accident Severity")

# 2. 100% Stacked Bar Chart: Accident Severity Share within Each AQI Class
ct1_pct = ct1.div(ct1.sum(axis=1), axis=0) * 100
ct1_pct.plot(kind="bar", stacked=True, colormap="RdYlGn_r", ax=axes[0, 1], width=0.75)
axes[0, 1].set_title("100% Stacked Bar: Accident Severity Proportion by AQI Class", fontweight="bold")
axes[0, 1].set_ylabel("Percentage of Records (%)")
axes[0, 1].set_xlabel("Balanced AQI Class")
axes[0, 1].tick_params(axis="x", rotation=20)
axes[0, 1].legend(title="Severity", bbox_to_anchor=(1.01, 1), loc="upper left")

# 3. Heatmap: Season vs Top 10 Accident Reasons (Excluding 'No Accident')
top_reasons = df[df["reason"] != "No Accident"]["reason"].value_counts().head(10).index
ct2 = pd.crosstab(df["reason"], df["season"]).loc[top_reasons]
sns.heatmap(ct2, annot=True, fmt="d", cmap="Blues", ax=axes[1, 0])
axes[1, 0].set_title("Contingency Heatmap: Top 10 Accident Reasons vs. Season", fontweight="bold")
axes[1, 0].set_ylabel("Accident Reason")
axes[1, 0].set_xlabel("Season")

# 4. Clustered Bar Chart: Disease Count by Season
disease_only_df = df[df["disease"] != "No Disease"]
sns.countplot(data=disease_only_df, x="season", hue="disease", palette="Set1", ax=axes[1, 1])
axes[1, 1].set_title("Clustered Bar Chart: Disease Cases Across Meteorological Seasons", fontweight="bold")
axes[1, 1].set_xlabel("Season")
axes[1, 1].set_ylabel("Number of Case Days")
axes[1, 1].legend(title="Disease", fontsize=8.5)

plt.tight_layout(rect=[0, 0, 1, 0.95])
out1 = os.path.join(charts_dir, "05_cross_target_heatmaps_and_stacked_bars.png")
plt.savefig(out1, dpi=300)
plt.close()

print(f"[SAVED] {out1}")
