import os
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
