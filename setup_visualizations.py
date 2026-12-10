import os

folder = os.path.dirname(os.path.abspath(__file__))

viz_scripts = {}

# ==============================================================================
# VIZ 01: UNIVARIATE NUMERIC TARGET DISTRIBUTIONS
# ==============================================================================
viz_scripts["viz_01_univariate_numeric_targets.py"] = r'''import os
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
'''

# ==============================================================================
# VIZ 02: UNIVARIATE CATEGORICAL TARGET DISTRIBUTIONS
# ==============================================================================
viz_scripts["viz_02_univariate_categorical_targets.py"] = r'''import os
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
'''

# ==============================================================================
# VIZ 03: BIVARIATE CONTINUOUS VS CATEGORICAL TARGETS
# ==============================================================================
viz_scripts["viz_03_bivariate_continuous_vs_categorical.py"] = r'''import os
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
'''

# ==============================================================================
# VIZ 04: BIVARIATE NUMERIC RELATIONSHIPS (SCATTER, REGRESSION, HEXBIN)
# ==============================================================================
viz_scripts["viz_04_bivariate_numeric_relationships.py"] = r'''import os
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
'''

# ==============================================================================
# VIZ 05: CATEGORICAL CROSS-TARGET HEATMAPS & STACKED BAR CHARTS
# ==============================================================================
viz_scripts["viz_05_categorical_cross_target_heatmaps.py"] = r'''import os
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
'''

# ==============================================================================
# VIZ 06: TIME-SERIES & SEASONAL TRENDS ACROSS TARGETS
# ==============================================================================
viz_scripts["viz_06_time_series_and_seasonal_trends.py"] = r'''import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

folder = os.path.dirname(os.path.abspath(__file__))
charts_dir = os.path.join(folder, "charts")
os.makedirs(charts_dir, exist_ok=True)

df = pd.read_csv(os.path.join(folder, "aqi_step8_outlier_flagged.csv"))
df["date"] = pd.to_datetime(df["date"])
sns.set_theme(style="whitegrid")

print("=" * 80)
print("VIZ 06: TIME-SERIES, MONTHLY, SEASONAL & DAY-OF-WEEK TARGET TRENDS")
print("=" * 80)

# 1. Monthly Trend Lines (Mean AQI & Total Accidents across Calendar Months)
month_order = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]
monthly = df.groupby("month_name").agg(
    mean_aqi=("aqi_value", "mean"),
    mean_accidents=("accidents", "mean"),
    disease_rate=("has_disease", lambda x: x.mean() * 100)
).reindex(month_order)

fig, axes = plt.subplots(3, 1, figsize=(15, 13), sharex=True)
fig.suptitle("Seasonal & Monthly Progression of All Target Variables", fontsize=16, fontweight="bold")

axes[0].plot(monthly.index, monthly["mean_aqi"], marker="o", color="#2c3e50", linewidth=2.5)
axes[0].fill_between(monthly.index, monthly["mean_aqi"], color="#2c3e50", alpha=0.15)
axes[0].set_ylabel("Mean AQI Value", fontweight="bold")
axes[0].set_title("Monthly Average AQI Trend", fontweight="bold")

axes[1].plot(monthly.index, monthly["mean_accidents"], marker="s", color="#c0392b", linewidth=2.5)
axes[1].fill_between(monthly.index, monthly["mean_accidents"], color="#c0392b", alpha=0.15)
axes[1].set_ylabel("Mean Accidents / Day", fontweight="bold")
axes[1].set_title("Monthly Average Accidents Trend", fontweight="bold")

axes[2].plot(monthly.index, monthly["disease_rate"], marker="^", color="#27ae60", linewidth=2.5)
axes[2].fill_between(monthly.index, monthly["disease_rate"], color="#27ae60", alpha=0.15)
axes[2].set_ylabel("Disease Incidence Rate (%)", fontweight="bold")
axes[2].set_title("Monthly Disease Incidence Rate (% of Records with Disease)", fontweight="bold")
axes[2].tick_params(axis="x", rotation=25)

plt.tight_layout(rect=[0, 0, 1, 0.95])
out1 = os.path.join(charts_dir, "06a_monthly_multi_target_trends.png")
plt.savefig(out1, dpi=300)
plt.close()

# 2. Daily Time-Series with 30-Day Rolling Moving Average
daily = df.groupby("date").agg(
    daily_aqi=("aqi_value", "mean"),
    daily_accidents=("accidents", "mean")
).sort_index()
daily["aqi_30d_ma"] = daily["daily_aqi"].rolling(30, min_periods=1).mean()
daily["acc_30d_ma"] = daily["daily_accidents"].rolling(30, min_periods=1).mean()

fig, axes = plt.subplots(2, 1, figsize=(16, 9), sharex=True)
fig.suptitle("Chronological Time-Series & 30-Day Rolling Moving Averages", fontsize=15, fontweight="bold")

axes[0].plot(daily.index, daily["daily_aqi"], color="#95a5a6", alpha=0.45, label="Daily Mean AQI")
axes[0].plot(daily.index, daily["aqi_30d_ma"], color="#1f618d", linewidth=2.2, label="30-Day Rolling Avg AQI")
axes[0].set_ylabel("AQI Value")
axes[0].legend()

axes[1].plot(daily.index, daily["daily_accidents"], color="#f5b7b1", alpha=0.5, label="Daily Mean Accidents")
axes[1].plot(daily.index, daily["acc_30d_ma"], color="#b03a2e", linewidth=2.2, label="30-Day Rolling Avg Accidents")
axes[1].set_ylabel("Accidents")
axes[1].legend()

plt.tight_layout(rect=[0, 0, 1, 0.94])
out2 = os.path.join(charts_dir, "06b_chronological_rolling_trends.png")
plt.savefig(out2, dpi=300)
plt.close()

print(f"[SAVED] {out1}")
print(f"[SAVED] {out2}")
'''

# ==============================================================================
# VIZ 07: GEOSPATIAL / REGIONAL STATE & CITY MULTI-TARGET VISUALIZATIONS
# ==============================================================================
viz_scripts["viz_07_geospatial_state_and_city_analysis.py"] = r'''import os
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
'''

# ==============================================================================
# VIZ 08: MULTIVARIATE CORRELATION HEATMAPS, PAIRPLOTS & POLLUTANT IMPACT
# ==============================================================================
viz_scripts["viz_08_multivariate_correlation_and_pairplots.py"] = r'''import os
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
'''

# ==============================================================================
# MASTER RUNNER: RUN ALL 8 VISUALIZATION SCRIPTS IN SEQUENCE
# ==============================================================================
viz_scripts["run_all_visualizations.py"] = r'''import os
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
'''

for fname, content in viz_scripts.items():
    with open(os.path.join(folder, fname), "w", encoding="utf-8") as f:
        f.write(content.lstrip("\n"))
    print(f"Created: {fname}")

print("\nAll 9 visualization scripts generated successfully!")