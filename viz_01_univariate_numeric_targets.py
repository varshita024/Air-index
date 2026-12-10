import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

folder = os.path.dirname(os.path.abspath(__file__))
charts_dir = os.path.join(folder, "charts")
os.makedirs(charts_dir, exist_ok=True)

df = pd.read_csv(os.path.join(folder, "aqi_step8_outlier_flagged.csv"))
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 80)
print("VIZ 01: UNIVARIATE NUMERIC TARGET DISTRIBUTIONS (AQI & ACCIDENTS)")
print("=" * 80)

# 1. 2x3 Distribution Grid: Histogram+KDE, Boxplot, Violin Plot for aqi_value & accidents
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle("Univariate Distribution Analysis of Numeric Targets (AQI Value & Accidents)", fontsize=16, fontweight="bold")

targets = [
    ("aqi_value", "AQI Value", "#2b5c8f"),
    ("accidents", "Number of Accidents", "#c0392b")
]

for row_idx, (col, label, color) in enumerate(targets):
    # Histogram + KDE
    sns.histplot(df[col], kde=True, bins=30, color=color, ax=axes[row_idx, 0])
    axes[row_idx, 0].axvline(df[col].mean(), color="black", linestyle="--", linewidth=1.5, label=f"Mean: {df[col].mean():.2f}")
    axes[row_idx, 0].axvline(df[col].median(), color="orange", linestyle="-.", linewidth=1.5, label=f"Median: {df[col].median():.2f}")
    axes[row_idx, 0].set_title(f"{label} - Histogram & KDE", fontweight="bold")
    axes[row_idx, 0].set_xlabel(label)
    axes[row_idx, 0].legend()

    # Box Plot
    sns.boxplot(x=df[col], color=color, ax=axes[row_idx, 1], flierprops={"marker": "o", "markersize": 3})
    axes[row_idx, 1].set_title(f"{label} - Box Plot (IQR & Outliers)", fontweight="bold")
    axes[row_idx, 1].set_xlabel(label)

    # Violin Plot
    sns.violinplot(x=df[col], color=color, inner="quartile", ax=axes[row_idx, 2])
    axes[row_idx, 2].set_title(f"{label} - Violin Plot (Density & Quartiles)", fontweight="bold")
    axes[row_idx, 2].set_xlabel(label)

plt.tight_layout(rect=[0, 0, 1, 0.95])
out1 = os.path.join(charts_dir, "01_univariate_numeric_targets.png")
plt.savefig(out1, dpi=300)
plt.close()

# 2. ECDF (Empirical Cumulative Distribution Function) Plot
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Empirical Cumulative Distribution Functions (ECDF) of Targets", fontsize=14, fontweight="bold")

for idx, (col, label, color) in enumerate(targets):
    sns.ecdfplot(data=df, x=col, color=color, linewidth=2.2, ax=axes[idx])
    axes[idx].set_title(f"ECDF of {label}", fontweight="bold")
    axes[idx].set_xlabel(label)
    axes[idx].set_ylabel("Cumulative Proportion")

plt.tight_layout(rect=[0, 0, 1, 0.93])
out2 = os.path.join(charts_dir, "01b_ecdf_numeric_targets.png")
plt.savefig(out2, dpi=300)
plt.close()

print(f"[SAVED] {out1}")
print(f"[SAVED] {out2}")
