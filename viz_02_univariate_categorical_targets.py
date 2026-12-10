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
print("VIZ 02: UNIVARIATE CATEGORICAL TARGET DISTRIBUTIONS")
print("=" * 80)

# 1. 2x2 Grid: Air Quality Status, Balanced AQI Class, Disease, Accident Severity
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle("Categorical Target Class Distributions (Counts & Percentages)", fontsize=16, fontweight="bold")

cat_configs = [
    ("air_quality_status", "Air Quality Status (6 Classes)", "viridis", axes[0, 0]),
    ("balanced_aqi_class", "Balanced AQI Class (5 Classes)", "crest", axes[0, 1]),
    ("disease", "Respiratory / Cardiovascular Disease Target", "magma", axes[1, 0]),
    ("accident_severity", "Accident Severity Tiers", "rocket", axes[1, 1])
]

total = len(df)
for col, title, palette, ax in cat_configs:
    order = df[col].value_counts().index
    sns.countplot(data=df, y=col, order=order, palette=palette, hue=col, legend=False, ax=ax)
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Record Count")
    ax.set_ylabel("")
    for p in ax.patches:
        count = int(p.get_width())
        pct = 100 * count / total
        ax.annotate(f" {count:,} ({pct:.1f}%)", (p.get_width(), p.get_y() + p.get_height() / 2),
                    va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, df[col].value_counts().max() * 1.22)

plt.tight_layout(rect=[0, 0, 1, 0.95])
out1 = os.path.join(charts_dir, "02a_categorical_targets_barplots.png")
plt.savefig(out1, dpi=300)
plt.close()

# 2. Donut Chart for Disease Breakdown (Excluding 'No Disease') + Pareto Chart for Accident Reasons
fig, axes = plt.subplots(1, 2, figsize=(17, 7))
fig.suptitle("Health Outcome Breakdown & Accident Reason Pareto Analysis", fontsize=15, fontweight="bold")

# Donut Chart: Disease Cases Only
disease_only = df[df["disease"] != "No Disease"]["disease"].value_counts()
colors = sns.color_palette("Set2", len(disease_only))
wedges, texts, autotexts = axes[0].pie(
    disease_only.values,
    labels=disease_only.index,
    autopct="%1.1f%%",
    startangle=140,
    colors=colors,
    pctdistance=0.80,
    wedgeprops={"width": 0.42, "edgecolor": "white"}
)
for t in autotexts:
    t.set_fontsize(9)
    t.set_fontweight("bold")
axes[0].set_title("Share of Diagnosed Diseases (When Air Quality >= Moderate)", fontweight="bold")

# Pareto Chart: Accident Reasons (Excluding 'No Accident')
reason_counts = df[df["reason"] != "No Accident"]["reason"].value_counts()
cum_pct = reason_counts.cumsum() / reason_counts.sum() * 100

ax_bar = axes[1]
ax_bar.bar(range(len(reason_counts)), reason_counts.values, color="#34495e", alpha=0.85)
ax_bar.set_xticks(range(len(reason_counts)))
ax_bar.set_xticklabels(reason_counts.index, rotation=45, ha="right", fontsize=8.5)
ax_bar.set_ylabel("Number of Accident Days", color="#34495e", fontweight="bold")
ax_bar.set_title("Pareto Chart of Environmental Accident Reasons", fontweight="bold")

ax_line = ax_bar.twinx()
ax_line.plot(range(len(reason_counts)), cum_pct.values, color="#e74c3c", marker="o", linewidth=2)
ax_line.axhline(80, color="gray", linestyle="--", linewidth=1)
ax_line.set_ylabel("Cumulative Percentage (%)", color="#e74c3c", fontweight="bold")
ax_line.set_ylim(0, 105)

plt.tight_layout(rect=[0, 0, 1, 0.93])
out2 = os.path.join(charts_dir, "02b_disease_donut_and_reason_pareto.png")
plt.savefig(out2, dpi=300)
plt.close()

print(f"[SAVED] {out1}")
print(f"[SAVED] {out2}")
