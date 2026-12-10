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
print("VIZ 07: REGIONAL STATE & CITY MULTI-TARGET COMPARISONS")
print("=" * 80)

state_df = df.groupby("state").agg(
    records=("aqi_value", "count"),
    mean_aqi=("aqi_value", "mean"),
    total_accidents=("accidents", "sum"),
    mean_accidents=("accidents", "mean"),
    disease_rate=("has_disease", lambda x: x.mean() * 100)
).reset_index()

# Filter states with at least 30 records for reliable comparison
state_filtered = state_df[state_df["records"] >= 30].sort_values(by="mean_aqi", ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(18, 8))
fig.suptitle("Regional Multi-Target Profiling Across Indian States", fontsize=16, fontweight="bold")

# 1. Top 15 States by Mean AQI
top15_states = state_filtered.head(15)
sns.barplot(data=top15_states, x="mean_aqi", y="state", palette="inferno", hue="state", legend=False, ax=axes[0])
axes[0].set_title("Top 15 States by Average AQI Value", fontweight="bold")
axes[0].set_xlabel("Mean AQI Value")
axes[0].set_ylabel("State")

# 2. Bubble Plot: State Mean AQI vs Mean Accidents (Bubble Size = Disease Rate %)
scatter = axes[1].scatter(
    state_filtered["mean_aqi"],
    state_filtered["mean_accidents"],
    s=state_filtered["disease_rate"] * 6,
    c=state_filtered["mean_aqi"],
    cmap="coolwarm",
    alpha=0.8,
    edgecolors="black"
)
for _, row in state_filtered.head(10).iterrows():
    axes[1].annotate(row["state"], (row["mean_aqi"] + 2, row["mean_accidents"]), fontsize=8.5, fontweight="bold")

fig.colorbar(scatter, ax=axes[1], label="Mean AQI")
axes[1].set_title("State Bubble Matrix: Mean AQI vs. Mean Accidents (Size = Disease Rate %)", fontweight="bold")
axes[1].set_xlabel("Mean AQI Value")
axes[1].set_ylabel("Mean Accidents per Record")

plt.tight_layout(rect=[0, 0, 1, 0.94])
out1 = os.path.join(charts_dir, "07a_state_multi_target_analysis.png")
plt.savefig(out1, dpi=300)
plt.close()

# 3. Lollipop Chart: Top 20 Most Polluted Areas / Cities
area_df = (
    df.groupby("area")
    .agg(records=("aqi_value", "count"), mean_aqi=("aqi_value", "mean"))
    .query("records >= 15")
    .sort_values(by="mean_aqi", ascending=True)
    .tail(20)
)

fig, ax = plt.subplots(figsize=(12, 8))
ax.hlines(y=area_df.index, xmin=0, xmax=area_df["mean_aqi"], color="#3498db", linewidth=2.5)
ax.plot(area_df["mean_aqi"], area_df.index, "o", markersize=8, color="#e74c3c")
for idx, val in enumerate(area_df["mean_aqi"]):
    ax.text(val + 3, idx, f"{val:.1f}", va="center", fontsize=9, fontweight="bold")

ax.set_title("Top 20 Most Polluted Cities / Areas (Lollipop Chart)", fontsize=14, fontweight="bold")
ax.set_xlabel("Average AQI Value")
ax.set_xlim(0, area_df["mean_aqi"].max() * 1.15)
plt.tight_layout()
out2 = os.path.join(charts_dir, "07b_top20_areas_lollipop.png")
plt.savefig(out2, dpi=300)
plt.close()

print(f"[SAVED] {out1}")
print(f"[SAVED] {out2}")
