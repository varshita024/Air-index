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
print("VIZ 03: BIVARIATE CONTINUOUS TARGETS vs CATEGORICAL TARGETS")
print("=" * 80)

# 1. AQI Value & Accidents across Disease Classes (Box + Violin Plots)
fig, axes = plt.subplots(2, 2, figsize=(17, 12))
fig.suptitle("AQI Value & Accidents Distribution Across Health Outcomes (Disease)", fontsize=16, fontweight="bold")

disease_order = ["No Disease", "Asthma", "Bronchitis", "Chronic obstructive pulmonary disease (COPD)", "Ischaemic heart disease"]
short_labels = ["No Disease", "Asthma", "Bronchitis", "COPD", "Ischaemic Heart Disease"]

sns.boxplot(data=df, x="disease", y="aqi_value", order=disease_order, palette="YlOrRd", hue="disease", legend=False, ax=axes[0, 0])
axes[0, 0].set_title("AQI Value Range by Disease Category (Box Plot)", fontweight="bold")
axes[0, 0].set_xticklabels(short_labels, rotation=15)
axes[0, 0].set_xlabel("")

sns.violinplot(data=df, x="disease", y="aqi_value", order=disease_order, palette="YlOrRd", hue="disease", legend=False, inner="quartile", ax=axes[0, 1])
axes[0, 1].set_title("AQI Value Density by Disease Category (Violin Plot)", fontweight="bold")
axes[0, 1].set_xticklabels(short_labels, rotation=15)
axes[0, 1].set_xlabel("")

sns.boxplot(data=df, x="disease", y="accidents", order=disease_order, palette="PuBuGn", hue="disease", legend=False, ax=axes[1, 0])
axes[1, 0].set_title("Accidents Count Distribution by Disease Category", fontweight="bold")
axes[1, 0].set_xticklabels(short_labels, rotation=15)
axes[1, 0].set_xlabel("")

sns.barplot(data=df, x="disease", y="accidents", order=disease_order, palette="PuBuGn", hue="disease", legend=False, errorbar=("ci", 95), ax=axes[1, 1])
axes[1, 1].set_title("Mean Accidents (with 95% CI) by Disease Category", fontweight="bold")
axes[1, 1].set_xticklabels(short_labels, rotation=15)
axes[1, 1].set_xlabel("")

plt.tight_layout(rect=[0, 0, 1, 0.95])
out1 = os.path.join(charts_dir, "03a_targets_by_disease.png")
plt.savefig(out1, dpi=300)
plt.close()

# 2. Mean Accidents & Mean AQI by Accident Reason (Top 15 Causes)
fig, axes = plt.subplots(1, 2, figsize=(18, 7))
fig.suptitle("Target Comparison Across Environmental Accident Reasons", fontsize=15, fontweight="bold")

reason_order = df.groupby("reason")["accidents"].mean().sort_values(ascending=False).index

sns.barplot(data=df, y="reason", x="accidents", order=reason_order, palette="Reds_r", hue="reason", legend=False, ax=axes[0])
axes[0].set_title("Mean Accidents per Day by Environmental Reason", fontweight="bold")
axes[0].set_xlabel("Average Accidents")
axes[0].set_ylabel("Environmental Reason")

sns.barplot(data=df, y="reason", x="aqi_value", order=reason_order, palette="Blues_r", hue="reason", legend=False, ax=axes[1])
axes[1].set_title("Mean AQI Value Associated with Each Accident Reason", fontweight="bold")
axes[1].set_xlabel("Average AQI Value")
axes[1].set_ylabel("")

plt.tight_layout(rect=[0, 0, 1, 0.93])
out2 = os.path.join(charts_dir, "03b_targets_by_accident_reason.png")
plt.savefig(out2, dpi=300)
plt.close()

print(f"[SAVED] {out1}")
print(f"[SAVED] {out2}")
