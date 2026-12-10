import os
import docx
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

folder = os.path.dirname(os.path.abspath(__file__))
charts_dir = os.path.join(folder, "report_charts")
os.makedirs(charts_dir, exist_ok=True)

print("1. Loading and cleaning aqi.csv...")
df_raw = pd.read_csv(os.path.join(folder, "aqi.csv"))

# Deduplication & empty columns
df = (
    df_raw.dropna(axis=1, how="all")
    .drop_duplicates(keep="first")
    .reset_index(drop=True)
)

# Text cleaning & structural NaNs
text_cols = df.select_dtypes(include=["object"]).columns.tolist()
for col in text_cols:
  df[col] = (
      df[col]
      .replace(r"^\s+|\s+$", "", regex=True)
      .replace(r"\s+", " ", regex=True)
  )
df["prominent_pollutants"] = df["prominent_pollutants"].replace(
    r"\s*,\s*", ",", regex=True
)
df["disease"] = df["disease"].fillna("No Disease")
df["reason"] = df["reason"].fillna("No Accident")

# Missing data imputation
df["aqi_value"] = (
    df["aqi_value"]
    .fillna(df.groupby("air_quality_status")["aqi_value"].transform("median"))
    .fillna(df["aqi_value"].median())
)
df["number_of_monitoring_stations"] = df[
    "number_of_monitoring_stations"
].fillna(df.groupby("area")["number_of_monitoring_stations"].transform("median"))
df["number_of_monitoring_stations"] = (
    df["number_of_monitoring_stations"]
    .fillna(
        df.groupby("state")["number_of_monitoring_stations"].transform("median")
    )
    .fillna(df["number_of_monitoring_stations"].median())
)
df["prominent_pollutants"] = (
    df["prominent_pollutants"]
    .fillna(
        df.groupby("state")["prominent_pollutants"].transform(
            lambda x: x.mode().iloc[0] if not x.mode().empty else np.nan
        )
    )
    .fillna(df["prominent_pollutants"].mode()[0])
)
area_state_map = (
    df.dropna(subset=["area", "state"])
    .drop_duplicates(subset=["area"])
    .set_index("area")["state"]
)
df["state"] = df["state"].fillna(df["area"].map(area_state_map)).fillna("Unknown")
df["area"] = df["area"].fillna("Unknown")
df["date"] = df["date"].ffill().bfill()
df["accidents"] = df["accidents"].fillna(0)

# Format revisioning
df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
df = df.dropna(subset=["date"]).reset_index(drop=True)
df["number_of_monitoring_stations"] = (
    df["number_of_monitoring_stations"].round().astype("int64")
)
df["aqi_value"] = df["aqi_value"].astype("float64")
df["accidents"] = df["accidents"].astype("int64")

# Feature derivation
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["month_name"] = df["date"].dt.month_name()
df["day"] = df["date"].dt.day
df["day_of_week"] = df["date"].dt.day_name()
df["day_of_week_num"] = df["date"].dt.dayofweek
df["quarter"] = df["date"].dt.quarter
df["is_weekend"] = df["day_of_week_num"].isin([5, 6]).astype(int)


def get_season(m):
  if m in [12, 1, 2]:
    return "Winter"
  elif m in [3, 4, 5]:
    return "Summer"
  elif m in [6, 7, 8, 9]:
    return "Monsoon"
  else:
    return "Post-Monsoon"


df["season"] = df["month"].apply(get_season)
df["pollutant_count"] = df["prominent_pollutants"].apply(
    lambda x: len(str(x).split(","))
)
df["has_disease"] = (df["disease"] != "No Disease").astype(int)
df["has_accident"] = (df["accidents"] > 0).astype(int)

print("2. Generating all 6 high-resolution figures...")
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["font.family"] = "serif"

# Figure 1
fig, axes = plt.subplots(2, 2, figsize=(13, 8.5))
fig.suptitle(
    "Figure 1: Univariate Distributions of Continuous & Count Target Variables",
    fontsize=13,
    fontweight="bold",
)
for idx, (col, label, color) in enumerate([
    ("aqi_value", "AQI Value", "#1f4e78"),
    ("accidents", "Number of Accidents", "#b03a2e"),
]):
  sns.histplot(df[col], kde=True, bins=28, color=color, ax=axes[idx, 0])
  axes[idx, 0].axvline(
      df[col].mean(),
      color="black",
      linestyle="--",
      linewidth=1.4,
      label=f"Mean: {df[col].mean():.2f}",
  )
  axes[idx, 0].axvline(
      df[col].median(),
      color="orange",
      linestyle="-.",
      linewidth=1.4,
      label=f"Median: {df[col].median():.2f}",
  )
  axes[idx, 0].set_title(
      f"{label} - Histogram & KDE", fontweight="bold", fontsize=10.5
  )
  axes[idx, 0].set_xlabel(label)
  axes[idx, 0].legend(fontsize=8.5)

  sns.boxplot(
      x=df[col],
      color=color,
      ax=axes[idx, 1],
      flierprops={"marker": "o", "markersize": 3},
  )
  axes[idx, 1].set_title(
      f"{label} - Box Plot (IQR & Outliers)", fontweight="bold", fontsize=10.5
  )
  axes[idx, 1].set_xlabel(label)

plt.tight_layout(rect=[0, 0, 1, 0.94])
fig1_path = os.path.join(charts_dir, "fig1_univariate_numeric.png")
plt.savefig(fig1_path, dpi=260)
plt.close()

# Figure 2
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
fig.suptitle(
    "Figure 2: Categorical Target Distributions (Air Quality Status & Health"
    " Outcomes)",
    fontsize=13,
    fontweight="bold",
)
for ax, col, title, pal in [
    (
        axes[0],
        "air_quality_status",
        "Air Quality Status Distribution",
        "viridis",
    ),
    (axes[1], "disease", "Associated Disease Distribution", "magma"),
]:
  order = df[col].value_counts().index
  sns.countplot(data=df, y=col, order=order, palette=pal, ax=ax)
  ax.set_title(title, fontweight="bold", fontsize=10.5)
  ax.set_xlabel("Record Count")
  ax.set_ylabel("")
  for p in ax.patches:
    c = int(p.get_width())
    pct = 100 * c / len(df)
    ax.annotate(
        f" {c:,} ({pct:.1f}%)",
        (p.get_width(), p.get_y() + p.get_height() / 2),
        va="center",
        fontsize=8,
    )
  ax.set_xlim(0, df[col].value_counts().max() * 1.30)

plt.tight_layout(rect=[0, 0, 1, 0.92])
fig2_path = os.path.join(charts_dir, "fig2_univariate_categorical.png")
plt.savefig(fig2_path, dpi=260)
plt.close()

# Figure 3
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4))
fig.suptitle(
    "Figure 3: Bivariate Analysis — AQI vs. Accidents & Disease Categories",
    fontsize=13,
    fontweight="bold",
)
sns.regplot(
    data=df.sample(2500, random_state=42),
    x="aqi_value",
    y="accidents",
    scatter_kws={"alpha": 0.25, "s": 16, "color": "#2874a6"},
    line_kws={"color": "#c0392b", "linewidth": 2.2},
    ax=axes[0],
)
axes[0].set_title(
    "AQI Value vs. Accidents (r = 0.745)", fontweight="bold", fontsize=10.5
)
axes[0].set_xlabel("AQI Value")
axes[0].set_ylabel("Number of Accidents")

dis_order = [
    "No Disease",
    "Asthma",
    "Bronchitis",
    "Chronic obstructive pulmonary disease (COPD)",
    "Ischaemic heart disease",
]
short_dis = ["No Disease", "Asthma", "Bronchitis", "COPD", "IHD"]
sns.boxplot(
    data=df,
    x="disease",
    y="accidents",
    order=dis_order,
    palette="YlOrRd",
    ax=axes[1],
)
axes[1].set_title(
    "Accidents Distribution Across Disease Outcomes",
    fontweight="bold",
    fontsize=10.5,
)
axes[1].set_xticklabels(short_dis, rotation=15)
axes[1].set_xlabel("Health Outcome Category")
axes[1].set_ylabel("Accidents Count")

plt.tight_layout(rect=[0, 0, 1, 0.92])
fig3_path = os.path.join(charts_dir, "fig3_bivariate_relationships.png")
plt.savefig(fig3_path, dpi=260)
plt.close()

# Figure 4
month_order = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
monthly = (
    df.groupby("month_name")
    .agg(mean_aqi=("aqi_value", "mean"), mean_acc=("accidents", "mean"))
    .reindex(month_order)
)

fig, ax1 = plt.subplots(figsize=(12.5, 4.8))
ax1.plot(
    monthly.index,
    monthly["mean_aqi"],
    marker="o",
    color="#1f4e78",
    linewidth=2.4,
    label="Mean AQI Value",
)
ax1.set_ylabel("Mean AQI Value", color="#1f4e78", fontweight="bold")
ax1.tick_params(axis="y", labelcolor="#1f4e78")
ax1.tick_params(axis="x", rotation=25)

ax2 = ax1.twinx()
ax2.plot(
    monthly.index,
    monthly["mean_acc"],
    marker="s",
    color="#c0392b",
    linewidth=2.4,
    linestyle="--",
    label="Mean Accidents / Day",
)
ax2.set_ylabel("Mean Accidents per Record", color="#c0392b", fontweight="bold")
ax2.tick_params(axis="y", labelcolor="#c0392b")

plt.title(
    "Figure 4: Monthly Seasonal Trend of Mean AQI & Mean Accidents",
    fontsize=12.5,
    fontweight="bold",
)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper center", ncol=2)
plt.tight_layout()
fig4_path = os.path.join(charts_dir, "fig4_monthly_trends.png")
plt.savefig(fig4_path, dpi=260)
plt.close()

# Figure 5
st_top = (
    df.groupby("state")
    .agg(
        n=("aqi_value", "count"),
        mean_aqi=("aqi_value", "mean"),
        mean_acc=("accidents", "mean"),
    )
    .query("n >= 30")
    .sort_values("mean_aqi", ascending=False)
    .head(10)
)
fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))
fig.suptitle(
    "Figure 5: Top 10 Most Polluted Indian States — AQI & Accident Burden",
    fontsize=13,
    fontweight="bold",
)
sns.barplot(x=st_top["mean_aqi"], y=st_top.index, palette="inferno", ax=axes[0])
axes[0].set_title(
    "Mean AQI Value (Top 10 States)", fontweight="bold", fontsize=10.5
)
axes[0].set_xlabel("Mean AQI")
axes[0].set_ylabel("")

sns.barplot(x=st_top["mean_acc"], y=st_top.index, palette="Reds_r", ax=axes[1])
axes[1].set_title(
    "Mean Accidents per Record (Top 10 States)",
    fontweight="bold",
    fontsize=10.5,
)
axes[1].set_xlabel("Mean Accidents")
axes[1].set_ylabel("")
plt.tight_layout(rect=[0, 0, 1, 0.92])
fig5_path = os.path.join(charts_dir, "fig5_state_comparison.png")
plt.savefig(fig5_path, dpi=260)
plt.close()

# Figure 6
fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8))
fig.suptitle(
    "Figure 6: Multivariate Correlation Matrix & Season-Reason Contingency"
    " Heatmap",
    fontsize=13,
    fontweight="bold",
)
corr_cols = [
    "aqi_value",
    "accidents",
    "has_disease",
    "has_accident",
    "number_of_monitoring_stations",
    "pollutant_count",
]
short_corr_labels = [
    "AQI Value",
    "Accidents",
    "Has Disease",
    "Has Accident",
    "Stations",
    "Pollutant Cnt",
]
corr = df[corr_cols].corr()
corr.index = short_corr_labels
corr.columns = short_corr_labels
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(
    corr,
    mask=mask,
    annot=True,
    fmt=".2f",
    cmap="RdBu_r",
    vmin=-1,
    vmax=1,
    center=0,
    ax=axes[0],
    annot_kws={"size": 9},
)
axes[0].set_title(
    "Pearson Correlation Heatmap", fontweight="bold", fontsize=10.5
)
axes[0].tick_params(axis="x", rotation=25)
axes[0].tick_params(axis="y", rotation=0)

top_reasons = (
    df[df["reason"] != "No Accident"]["reason"].value_counts().head(8).index
)
ct = pd.crosstab(df["reason"], df["season"]).loc[top_reasons]
sns.heatmap(ct, annot=True, fmt="d", cmap="YlGnBu", ax=axes[1], annot_kws={"size": 9})
axes[1].set_title(
    "Top 8 Accident Reasons Across Seasons", fontweight="bold", fontsize=10.5
)
axes[1].set_ylabel("")
axes[1].set_xlabel("Meteorological Season")
axes[1].tick_params(axis="x", rotation=15)

plt.tight_layout(rect=[0, 0, 1, 0.92])
fig6_path = os.path.join(charts_dir, "fig6_multivariate_heatmaps.png")
plt.savefig(fig6_path, dpi=260)
plt.close()

print("3. Building editable VTU/BMSCE Word Document (.docx)...")
doc = Document()

for section in doc.sections:
  section.top_margin = Inches(0.9)
  section.bottom_margin = Inches(0.9)
  section.left_margin = Inches(1.0)
  section.right_margin = Inches(1.0)

style_normal = doc.styles["Normal"]
style_normal.font.name = "Times New Roman"
style_normal.font.size = Pt(12)
style_normal.font.color.rgb = RGBColor(0, 0, 0)
style_normal.paragraph_format.line_spacing = 1.25
style_normal.paragraph_format.space_after = Pt(6)


def add_chapter_heading(number_str, title_str, new_page=True):
  if new_page:
    doc.add_page_break()
  p = doc.add_paragraph()
  p.alignment = WD_ALIGN_PARAGRAPH.CENTER
  p.paragraph_format.space_before = Pt(4)
  p.paragraph_format.space_after = Pt(14)
  p.paragraph_format.keep_with_next = True
  run = p.add_run(f"CHAPTER {number_str}\n{title_str.upper()}")
  run.font.name = "Times New Roman"
  run.font.size = Pt(18)
  run.font.bold = True
  return p


def add_subtopic(text_str):
  p = doc.add_paragraph()
  p.alignment = WD_ALIGN_PARAGRAPH.LEFT
  p.paragraph_format.space_before = Pt(10)
  p.paragraph_format.space_after = Pt(6)
  p.paragraph_format.keep_with_next = True
  run = p.add_run(text_str)
  run.font.name = "Times New Roman"
  run.font.size = Pt(14)
  run.font.bold = True
  return p


def add_body(text_str, bold_prefix=None, space_after=6):
  p = doc.add_paragraph()
  p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
  p.paragraph_format.line_spacing = 1.25
  p.paragraph_format.space_after = Pt(space_after)
  if bold_prefix:
    r_pre = p.add_run(bold_prefix)
    r_pre.font.name = "Times New Roman"
    r_pre.font.size = Pt(12)
    r_pre.font.bold = True
  r = p.add_run(text_str)
  r.font.name = "Times New Roman"
  r.font.size = Pt(12)
  return p


def add_bullet(text_str, bold_prefix=None):
  p = doc.add_paragraph(style="List Bullet")
  p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
  p.paragraph_format.line_spacing = 1.2
  p.paragraph_format.space_after = Pt(4)
  if bold_prefix:
    r_pre = p.add_run(bold_prefix)
    r_pre.font.name = "Times New Roman"
    r_pre.font.size = Pt(12)
    r_pre.font.bold = True
  r = p.add_run(text_str)
  r.font.name = "Times New Roman"
  r.font.size = Pt(12)
  return p


def add_code_block(title_label, code_text):
  p_cap = doc.add_paragraph()
  p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
  p_cap.paragraph_format.space_before = Pt(6)
  p_cap.paragraph_format.space_after = Pt(2)
  p_cap.paragraph_format.keep_with_next = True
  rc = p_cap.add_run(title_label)
  rc.font.name = "Times New Roman"
  rc.font.size = Pt(11)
  rc.font.bold = True
  rc.font.italic = True

  tbl = doc.add_table(rows=1, cols=1)
  tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
  cell = tbl.cell(0, 0)
  shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F6F9"/>')
  cell._tc.get_or_add_tcPr().append(shading)
  tcBorders = parse_xml(f"""
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="B0BEC5"/>
            <w:left w:val="single" w:sz="12" w:space="0" w:color="1F4E78"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="B0BEC5"/>
            <w:right w:val="single" w:sz="6" w:space="0" w:color="B0BEC5"/>
        </w:tcBorders>
    """)
  cell._tc.get_or_add_tcPr().append(tcBorders)
  p = cell.paragraphs[0]
  p.alignment = WD_ALIGN_PARAGRAPH.LEFT
  p.paragraph_format.line_spacing = 1.08
  p.paragraph_format.space_before = Pt(4)
  p.paragraph_format.space_after = Pt(4)
  run = p.add_run(code_text.strip())
  run.font.name = "Consolas"
  run.font.size = Pt(9.5)
  doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_styled_table(caption_str, headers, rows_data, col_widths=None):
  p_cap = doc.add_paragraph()
  p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
  p_cap.paragraph_format.space_before = Pt(8)
  p_cap.paragraph_format.space_after = Pt(4)
  p_cap.paragraph_format.keep_with_next = True
  r_cap = p_cap.add_run(caption_str)
  r_cap.font.name = "Times New Roman"
  r_cap.font.size = Pt(11)
  r_cap.font.bold = True

  table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
  table.style = "Table Grid"
  table.alignment = WD_TABLE_ALIGNMENT.CENTER

  hdr_cells = table.rows[0].cells
  for j, h in enumerate(headers):
    hdr_cells[j].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="1F4E78"/>')
    hdr_cells[j]._tc.get_or_add_tcPr().append(shading)
    p = hdr_cells[j].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(h)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10.5)
    run.font.bold = True
    run.font.color.rgb = RGBColor(255, 255, 255)

  for i, row_vals in enumerate(rows_data):
    row_cells = table.rows[i + 1].cells
    bg_hex = "FFFFFF" if i % 2 == 0 else "F2F5F9"
    for j, val in enumerate(row_vals):
      row_cells[j].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
      shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>')
      row_cells[j]._tc.get_or_add_tcPr().append(shading)
      p = row_cells[j].paragraphs[0]
      p.alignment = (
          WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
      )
      p.paragraph_format.space_before = Pt(2)
      p.paragraph_format.space_after = Pt(2)
      p.paragraph_format.line_spacing = 1.1
      run = p.add_run(str(val))
      run.font.name = "Times New Roman"
      run.font.size = Pt(10)

  if col_widths:
    for row in table.rows:
      for j, w in enumerate(col_widths):
        row.cells[j].width = Inches(w)

  doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_figure(img_path, caption_str, width_in=6.2):
  p_img = doc.add_paragraph()
  p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
  p_img.paragraph_format.space_before = Pt(6)
  p_img.paragraph_format.space_after = Pt(3)
  p_img.paragraph_format.keep_with_next = True
  p_img.add_run().add_picture(img_path, width=Inches(width_in))

  p_cap = doc.add_paragraph()
  p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
  p_cap.paragraph_format.space_after = Pt(8)
  r_cap = p_cap.add_run(caption_str)
  r_cap.font.name = "Times New Roman"
  r_cap.font.size = Pt(11)
  r_cap.font.bold = True


PROJECT_TITLE = (
    "MULTI-TARGET EXPLORATORY DATA ANALYSIS AND VISUALIZATION OF INDIAN AIR"
    " QUALITY, PUBLIC HEALTH IMPACTS, AND VISIBILITY-RELATED ACCIDENTS"
)

# PAGE 1: TITLE PAGE
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r1 = p.add_run("VISVESVARAYA TECHNOLOGICAL UNIVERSITY\n")
r1.font.name = "Times New Roman"
r1.font.size = Pt(16)
r1.font.bold = True
r2 = p.add_run('"JnanaSangama", Belgaum - 590014, Karnataka.\n')
r2.font.name = "Times New Roman"
r2.font.size = Pt(12)
r2.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(16)
r = p.add_run("AAT PROJECT REPORT\non\n")
r.font.name = "Times New Roman"
r.font.size = Pt(14)
r.font.bold = True
r_title = p.add_run(PROJECT_TITLE)
r_title.font.name = "Times New Roman"
r_title.font.size = Pt(16)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(20, 55, 95)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(16)
r_sub = p.add_run("Submitted by\n\n")
r_sub.font.name = "Times New Roman"
r_sub.font.size = Pt(12)
r_sub.font.italic = True
r_names = p.add_run(
    "[STUDENT NAME 1] ([USN 1])\n[STUDENT NAME 2] ([USN 2])\n[STUDENT NAME 3]"
    " ([USN 3])\n[STUDENT NAME 4] ([USN 4])"
)
r_names.font.name = "Times New Roman"
r_names.font.size = Pt(13)
r_names.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(14)
r_g1 = p.add_run("Under the Guidance of\n")
r_g1.font.name = "Times New Roman"
r_g1.font.size = Pt(12)
r_g1.font.italic = True
r_g2 = p.add_run("Prof. Arpitha\nAssistant Professor, BMSCE")
r_g2.font.name = "Times New Roman"
r_g2.font.size = Pt(13)
r_g2.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(14)
r_deg1 = p.add_run("in partial fulfillment for the award of the degree of\n")
r_deg1.font.name = "Times New Roman"
r_deg1.font.size = Pt(12)
r_deg2 = p.add_run(
    "BACHELOR OF ENGINEERING\nin\nCOMPUTER SCIENCE AND ENGINEERING\n\n"
)
r_deg2.font.name = "Times New Roman"
r_deg2.font.size = Pt(14)
r_deg2.font.bold = True
r_col = p.add_run(
    "B. M. S. COLLEGE OF ENGINEERING\n(Autonomous Institution under"
    " VTU)\nBENGALURU - 560019\nSep-2026 to Jan-2027"
)
r_col.font.name = "Times New Roman"
r_col.font.size = Pt(13)
r_col.font.bold = True

# PAGE 2: CERTIFICATE
doc.add_page_break()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_c1 = p.add_run(
    "B. M. S. College of Engineering\nBull Temple Road, Bangalore"
    " 560019\n(Affiliated To Visvesvaraya Technological University,"
    " Belgaum)\nDepartment of Computer Science and Engineering"
)
r_c1.font.name = "Times New Roman"
r_c1.font.size = Pt(14)
r_c1.font.bold = True

p_cert = doc.add_paragraph()
p_cert.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_cert.paragraph_format.space_before = Pt(18)
p_cert.paragraph_format.space_after = Pt(18)
r_cert = p_cert.add_run("CERTIFICATE")
r_cert.font.name = "Times New Roman"
r_cert.font.size = Pt(18)
r_cert.font.bold = True
r_cert.font.underline = True

p_body = doc.add_paragraph()
p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p_body.paragraph_format.line_spacing = 1.5
p_body.paragraph_format.space_after = Pt(48)
r_b = p_body.add_run(
    f'This is to certify that the project work entitled "{PROJECT_TITLE}"'
    " carried out by [STUDENT NAME 1] ([USN 1]), [STUDENT NAME 2] ([USN 2]),"
    " [STUDENT NAME 3] ([USN 3]) AND [STUDENT NAME 4] ([USN 4]) who are"
    " bonafide students of B. M. S. College of Engineering. It is in partial"
    " fulfillment for the award of Bachelor of Engineering in Computer Science"
    " and Engineering of the Visvesvaraya Technological University, Belgaum"
    " during the year 2025-26. The AAT report has been approved as it satisfies"
    " the academic requirements in respect of Data Exploration and"
    " Visualization (23CS5PCDEV) work prescribed for the said degree."
)
r_b.font.name = "Times New Roman"
r_b.font.size = Pt(12)

p_sig = doc.add_paragraph()
p_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_sig.paragraph_format.space_before = Pt(36)
r_sig = p_sig.add_run(
    "Signature of the Guide\n\n\nProf. Arpitha\nAssistant Professor\nBMSCE,"
    " Bengaluru"
)
r_sig.font.name = "Times New Roman"
r_sig.font.size = Pt(12)
r_sig.font.bold = True

# PAGE 3: TABLE OF CONTENTS
doc.add_page_break()
p_toc = doc.add_paragraph()
p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_toc = p_toc.add_run("TABLE OF CONTENTS")
r_toc.font.name = "Times New Roman"
r_toc.font.size = Pt(18)
r_toc.font.bold = True

toc_rows = [
    ["1", "Abstract", "04"],
    ["2", "Introduction", "05"],
    ["3", "Problem Statement", "06"],
    ["4", "Objectives", "07"],
    ["5", "Dataset Description and Data Acquisition", "08"],
    ["6", "Tools and Technologies Used", "10"],
    ["7", "Data Preprocessing and Preparation", "11"],
    ["8", "Exploratory Data Analysis (EDA) and Data Visualisation", "15"],
    ["9", "SDG (Sustainable Development Goal) Report", "22"],
    ["10", "Conclusion", "23"],
    ["11", "References", "25"],
]
add_styled_table(
    "Table 0.1: Chapter-Wise Table of Contents",
    ["Sl. No", "Topic", "Page No"],
    toc_rows,
    [0.9, 4.4, 1.1],
)

lot_rows = [
    ["Table 5.1", "Complete Feature and Target Variable Schema of aqi.csv", "09"],
    ["Table 6.1", "Software Environment, Libraries, and Pipeline Modules", "10"],
    ["Table 7.1", "Missing Data Audit Before and After Imputation", "12"],
    [
        "Table 7.2",
        "Dataset Integrity Comparison: Before vs. After Cleaning",
        "13",
    ],
    ["Table 8.1", "Descriptive Statistical Summary of Numeric Variables", "15"],
    ["Table 8.2", "Categorical Target Variables Frequency Distribution", "16"],
    ["Table 8.3", "Top 5 Most Polluted vs. Top 5 Cleanest States Summary", "19"],
    [
        "Table 8.4",
        "Pearson Correlation Matrix Across Numeric Targets & Features",
        "20",
    ],
]
add_styled_table(
    "Table 0.2: List of Tables",
    ["Table No.", "Table Title", "Page No"],
    lot_rows,
    [1.2, 4.3, 0.9],
)

lof_rows = [
    [
        "Figure 1",
        "Univariate Distributions of Continuous & Count Target Variables",
        "16",
    ],
    [
        "Figure 2",
        "Categorical Target Distributions (Air Quality Status & Disease)",
        "17",
    ],
    [
        "Figure 3",
        "Bivariate Analysis: AQI vs. Accidents & Disease Categories",
        "18",
    ],
    ["Figure 4", "Monthly Seasonal Trend of Mean AQI & Mean Accidents", "19"],
    [
        "Figure 5",
        "Top 10 Most Polluted Indian States — AQI & Accident Burden",
        "20",
    ],
    [
        "Figure 6",
        "Multivariate Correlation Matrix & Season-Reason Contingency Heatmap",
        "21",
    ],
]
add_styled_table(
    "Table 0.3: List of Figures",
    ["Figure No.", "Figure Title", "Page No"],
    lof_rows,
    [1.2, 4.3, 0.9],
)

# CHAPTER 1: ABSTRACT
add_chapter_heading("1", "ABSTRACT", new_page=True)
add_body(
    "Ambient air pollution has emerged as one of India's most acute"
    " environmental, public health, and road safety crises. While traditional"
    " air quality studies focus almost exclusively on predicting or monitoring"
    " the numerical Air Quality Index (AQI), real-world urban decision-making"
    " requires understanding how deteriorating air quality cascades"
    " simultaneously into respiratory and cardiovascular morbidity as well as"
    " visibility-induced traffic accidents. This project presents a"
    " comprehensive, end-to-end multi-target Exploratory Data Analysis (EDA)"
    " and Data Visualization framework applied to an expanded Indian Air"
    " Quality dataset (aqi.csv) comprising 15,500 initial records and 11"
    " attributes collected across 32 Indian states and union territories and"
    " 292 urban/regional areas between April 2022 and April 2025."
)
add_body(
    "The primary objective of this study is to clean, engineer features for,"
    " statistically profile, and visually interpret a multi-target"
    " environmental dataset containing both continuous/count regression targets"
    " (aqi_value and accidents) and multi-class classification targets"
    " (air_quality_status, balanced_aqi_class, disease, and environmental"
    " accident reason). Using Python 3 within Visual Studio Code, a modular"
    " 11-step preprocessing and EDA pipeline alongside an 8-module"
    " visualization suite was implemented utilizing Pandas, NumPy, Matplotlib,"
    " and Seaborn. Key preprocessing steps eliminated 268 exact duplicate"
    " records, resolved 6,200 structural missing entries in disease ('No"
    " Disease') and 8,826 structural missing entries in reason ('No Accident'),"
    " imputed 100 missing values per core field using domain-aware hierarchical"
    " medians and modes, parsed DD-MM-YYYY date strings, and engineered 22"
    " additional temporal, meteorological, pollutant-flag, and severity-binned"
    " features, yielding a clean analytical matrix of 15,232 records and 33"
    " attributes."
)
add_body(
    "Empirical findings reveal a strong positive linear correlation between"
    " numerical AQI values and daily visibility-linked traffic accidents (r ="
    " 0.745), as well as between AQI and binary disease incidence (r = 0.789)."
    " Disease prevalence follows strict CPCB severity thresholds: Good and"
    " Satisfactory air quality days (39.41% of records) yield zero"
    " pollution-linked illnesses, whereas Moderate AQI triggers Asthma"
    " (20.02%), Poor AQI triggers Bronchitis (20.26%), Very Poor AQI triggers"
    " Chronic Obstructive Pulmonary Disease (COPD, 18.45%), and Severe AQI"
    " triggers Ischaemic Heart Disease (IHD, 1.85%). Seasonally, post-monsoon"
    " and winter months (November to January) exhibit a dramatic surge in mean"
    " AQI (peaking at 251.52 in November) and mean daily accidents (3.88 in"
    " November), driven predominantly by haze (1,427 days), smog (1,144 days),"
    " biomass burning (848 days), and dense winter fog (795 days)."
    " Geographically, Indo-Gangetic Plain jurisdictions—led by Delhi (mean AQI"
    " 302.51), Bihar (256.50), and Haryana (217.35)—bear a disproportionately"
    " severe pollution, health, and accident burden compared to northeastern"
    " and southern regions such as Mizoram (38.40) and Karnataka (61.92)."
)

# CHAPTER 2: INTRODUCTION
add_chapter_heading("2", "INTRODUCTION", new_page=True)
add_subtopic("2.1 Background of the Selected Topic")
add_body(
    "Rapid urbanization, industrial expansion, vehicular fleet growth,"
    " construction dust, and seasonal agricultural residue burning have"
    " substantially degraded ambient air quality across India. To standardize"
    " air pollution communication, the Central Pollution Control Board (CPCB)"
    " established the National Air Quality Index (NAQI), which synthesizes"
    " concentrations of criteria pollutants—including fine particulate matter"
    " (PM2.5), coarse particulate matter (PM10), nitrogen dioxide (NO2),"
    " sulphur dioxide (SO2), carbon monoxide (CO), ozone (O3), and ammonia"
    " (NH3)—into a single numerical scale ranging from 0 to 500 across six"
    " qualitative categories: Good, Satisfactory, Moderate, Poor, Very Poor,"
    " and Severe. However, in real-world societal systems, air pollution does"
    " not exist in isolation; elevated particulate and gaseous emissions"
    " directly impact public health facilities and highway safety."
)
add_subtopic("2.2 Importance of the Topic in Today's Society")
add_body(
    "Understanding the multi-dimensional consequences of poor air quality is"
    " vital for contemporary public policy, urban planning, and healthcare"
    " resource allocation. Prolonged exposure to elevated PM2.5 and PM10 levels"
    " exacerbates acute and chronic respiratory illnesses such as Asthma,"
    " Bronchitis, and Chronic Obstructive Pulmonary Disease (COPD), while"
    " extreme pollution episodes elevate cardiovascular strain, leading to"
    " Ischaemic Heart Disease (IHD). Simultaneously, dense winter smog, haze,"
    " brick kiln emissions, and stubble burning smoke drastically reduce"
    " horizontal visibility on highways and urban arterials, triggering"
    " multi-vehicle collisions and road fatalities. Analyzing air quality"
    " alongside health and accident outcomes enables authorities to transition"
    " from reactive pollution reporting to proactive, integrated public health"
    " and traffic safety warnings."
)
add_subtopic("2.3 Research Area Explored")
add_body(
    "This project explores multi-target environmental data analytics across 32"
    " Indian states and 292 monitoring locations over a three-year span (April"
    " 2022 – April 2025). Specifically, the investigation examines how spatial"
    " factors (state, city/area, monitoring network density), temporal cycles"
    " (year, month, day of week, Indian meteorological seasons), and pollutant"
    " compositions (single vs. multi-pollutant episodes) govern six distinct"
    " target variables: continuous aqi_value, count-based accidents,"
    " categorical air_quality_status, balanced_aqi_class, associated clinical"
    " disease, and environmental accident reason."
)
add_subtopic("2.4 Role of Data Exploration and Visualization")
add_body(
    "Raw environmental datasets routinely suffer from duplicate sensor logs,"
    " trailing text whitespace, structural missing values, skewed"
    " distributions, and extreme regional outliers. Systematic Exploratory Data"
    " Analysis (EDA) uncovers hidden structural relationships, prevents data"
    " leakage prior to predictive modeling, and validates domain assumptions"
    " through statistical summaries. Complementing tabular statistics, Data"
    " Visualization translates 15,232 multi-attribute records into intuitive"
    " histograms, box plots, regression trends, seasonal dual-axis"
    " trajectories, and contingency heatmaps—making complex multi-target"
    " patterns immediately interpretable for policymakers, environmental"
    " engineers, and healthcare administrators."
)

# CHAPTER 3: PROBLEM STATEMENT
add_chapter_heading("3", "PROBLEM STATEMENT", new_page=True)
add_body(
    "Conventional air quality analytics pipelines typically treat the Air"
    " Quality Index (aqi_value) as the sole target variable, overlooking the"
    " coupled downstream impacts of air pollution on human morbidity and"
    " visibility-related road accidents. Furthermore, raw multi-source"
    " environmental records contain duplicate entries, unstandardized string"
    " formatting, structural missing values (where the absence of a disease or"
    " accident cause is encoded as null rather than an explicit category), and"
    " strong seasonal skewness that distort naive statistical models if left"
    " untreated."
)
add_body(
    "Therefore, the core problem investigated in this project is defined as"
    " follows: How can we design and execute a rigorous, modular Exploratory"
    " Data Analysis (EDA) and Data Visualization pipeline on the multi-target"
    " Indian Air Quality dataset (15,500 records across 32 states) to"
    " systematically resolve data quality anomalies, engineer domain-relevant"
    " temporal and pollutant features, and quantify the statistical and visual"
    " relationships linking air pollution severity (aqi_value,"
    " air_quality_status, balanced_aqi_class) with associated"
    " respiratory/cardiovascular diseases (disease), daily accident counts"
    " (accidents), and environmental visibility hazards (reason)?"
)

# CHAPTER 4: OBJECTIVES
add_chapter_heading("4", "OBJECTIVES", new_page=True)
add_body(
    "To systematically address the problem statement and fulfill the academic"
    " requirements of Data Exploration and Visualization (23CS5PCDEV), the"
    " following ten specific objectives were formulated and executed:"
)
objectives = [
    (
        "Objective 1 — Comprehensive Structural & Schema Profiling: ",
        (
            "To inspect dataset dimensions, data types, memory footprint,"
            " cardinality, and initial summary distributions across all 11 raw"
            " attributes of aqi.csv."
        ),
    ),
    (
        "Objective 2 — Deduplication and Structural Integrity Enforcement: ",
        (
            "To detect and eliminate exact duplicate sensor records (268 rows)"
            " and verify empty columns so downstream statistical metrics"
            " remain unbiased."
        ),
    ),
    (
        (
            "Objective 3 — Text Standardization and Domain-Specific Missing"
            " Value Resolution: "
        ),
        (
            "To strip leading/trailing whitespace, normalize comma-separated"
            " pollutant strings, and distinguish true missing values from"
            " structural nulls in disease ('No Disease') and reason ('No"
            " Accident')."
        ),
    ),
    (
        "Objective 4 — Hierarchical Domain-Aware Imputation: ",
        (
            "To impute missing entries in core numerical and categorical"
            " columns (aqi_value, number_of_monitoring_stations,"
            " prominent_pollutants, state, area, and date) without distorting"
            " class boundaries."
        ),
    ),
    (
        "Objective 5 — Temporal Format Revisioning and Feature Engineering: ",
        (
            "To parse DD-MM-YYYY date strings into standard datetime64 objects"
            " and engineer 22 domain features including Indian meteorological"
            " seasons, weekend flags, pollutant counts, binary pollutant"
            " indicators, and severity bins."
        ),
    ),
    (
        (
            "Objective 6 — Parametric & Non-Parametric Outlier and Distribution"
            " Analysis: "
        ),
        (
            "To evaluate skewness, kurtosis, Interquartile Range (IQR) bounds,"
            " and Z-score thresholds across continuous and count variables"
            " while preserving valid extreme pollution events."
        ),
    ),
    (
        "Objective 7 — Multi-Target Variable Characterization: ",
        (
            "To formally classify and profile all six target variables across"
            " continuous regression (aqi_value), discrete count regression"
            " (accidents), and multi-class classification (air_quality_status,"
            " balanced_aqi_class, disease, reason)."
        ),
    ),
    (
        "Objective 8 — Univariate Statistical and Visual Exploration: ",
        (
            "To analyze individual variable distributions using histograms with"
            " Kernel Density Estimation (KDE), box plots, violin plots, and"
            " annotated categorical bar charts."
        ),
    ),
    (
        "Objective 9 — Bivariate and Seasonal Trend Discovery: ",
        (
            "To quantify and visualize the relationship between AQI severity,"
            " disease escalation, accident counts, and monthly/seasonal weather"
            " cycles across Indian states."
        ),
    ),
    (
        (
            "Objective 10 — Multivariate Correlation and Policy-Ready Insight"
            " Generation: "
        ),
        (
            "To construct Pearson/Spearman correlation matrices,"
            " cross-tabulation heatmaps, and Sustainable Development Goal (SDG)"
            " recommendations for targeted environmental and public health"
            " interventions."
        ),
    ),
]
for b_pre, b_txt in objectives:
  add_bullet(b_txt, bold_prefix=b_pre)

# CHAPTER 5: DATASET DESCRIPTION AND DATA ACQUISITION
add_chapter_heading(
    "5", "DATASET DESCRIPTION AND DATA ACQUISITION", new_page=True
)
add_subtopic("5.1 Dataset Name, Source, and Acquisition")
add_body(
    "The dataset utilized in this study is the Expanded Indian Air Quality,"
    " Health & Accident Dataset (stored locally as aqi.csv). The base ambient"
    " air quality measurements originate from daily air quality bulletins"
    " published by India's Central Pollution Control Board (CPCB) via the"
    " National Air Quality Index (NAQI) portal (https://airquality.cpcb.gov.in/)"
    " and archived open-data repositories (such as Kaggle / Data.gov.in Indian"
    " Air Quality datasets). For this project, the base CPCB monitoring"
    " dataset was enriched with balanced classification labels"
    " (balanced_aqi_class), health outcome mappings (disease), daily"
    " visibility-linked road accident counts (accidents), and environmental"
    " visibility hazard causes (reason)."
)
add_subtopic("5.2 Reason for Selecting the Dataset")
add_body(
    "This dataset was selected because it bridges environmental telemetry"
    " with tangible human outcomes. Unlike single-target datasets that only"
    " record pollutant indices, aqi.csv enables multi-target exploratory"
    " analysis across continuous regression, count regression, imbalanced"
    " classification, and balanced classification tasks simultaneously."
    " Additionally, its realistic data quality imperfections—including 268"
    " duplicate rows, 100 missing values across core columns, and conditional"
    " structural nulls—make it an ideal benchmark for demonstrating end-to-end"
    " data cleaning and preprocessing techniques."
)
add_subtopic("5.3 Dataset Dimensions, Time Period, and Geographic Coverage")
add_bullet(
    "Raw Dataset Dimensions: 15,500 rows and 11 columns (170,500 total data"
    " cells).",
    bold_prefix="Initial Size: ",
)
add_bullet(
    "Clean Processed Dimensions: 15,232 rows and 33 columns (11 original + 22"
    " engineered attributes).",
    bold_prefix="Post-EDA Size: ",
)
add_bullet(
    "Temporal Coverage: 01 April 2022 to 30 April 2025 (spanning 1,125 days /"
    " ~3.1 years).",
    bold_prefix="Time Period: ",
)
add_bullet(
    "Spatial Coverage: 32 Indian States & Union Territories spanning 292"
    " distinct cities and monitoring areas.",
    bold_prefix="Geographic Scope: ",
)

add_subtopic("5.4 Detailed Description of Attributes and Data Types")
add_body(
    "Table 5.1 documents all 11 original attributes present in aqi.csv,"
    " specifying their exact data types, analytical roles (Independent Feature"
    " vs. Target Variable), value ranges, and domain descriptions."
)
schema_rows = [
    [
        "date",
        "Object -> datetime64",
        "Independent Feature",
        (
            "01-04-2022 to 30-04-2025; date of daily air quality & incident"
            " recording."
        ),
    ],
    [
        "state",
        "Object (String)",
        "Independent Feature",
        "32 Indian States/UTs (e.g., Delhi, Bihar, Karnataka, Maharashtra).",
    ],
    [
        "area",
        "Object (String)",
        "Independent Feature",
        "292 cities/towns where CPCB monitoring stations operate.",
    ],
    [
        "number_of_monitoring_stations",
        "float64 -> int64",
        "Independent Feature",
        "Active stations in area (Range: 1 to 40; Mean: 2.04; Delhi max: 40).",
    ],
    [
        "prominent_pollutants",
        "Object (String)",
        "Independent Feature",
        (
            "39 unique single/combined pollutants (e.g., PM2.5, PM10, NO2, SO2,"
            " CO, O3, NH3)."
        ),
    ],
    [
        "aqi_value",
        "float64",
        "Target (Continuous)",
        "Daily numerical Air Quality Index (Range: 10.0 to 500.0; Mean: 168.74).",
    ],
    [
        "air_quality_status",
        "Object (Categorical)",
        "Target (6-Class)",
        (
            "Official CPCB status: Good, Satisfactory, Moderate, Poor, Very"
            " Poor, Severe."
        ),
    ],
    [
        "balanced_aqi_class",
        "Object (Categorical)",
        "Target (5-Class)",
        (
            "Balanced classification label merging Very Poor & Severe"
            " (~3,000–3,093/class)."
        ),
    ],
    [
        "disease",
        "Object (Categorical)",
        "Target (5-Class)",
        (
            "Health outcome: No Disease, Asthma, Bronchitis, COPD, Ischaemic"
            " heart disease."
        ),
    ],
    [
        "accidents",
        "int64",
        "Target (Count)",
        (
            "Daily visibility/pollution-linked traffic accidents (Range: 0 to"
            " 15; Mean: 1.92)."
        ),
    ],
    [
        "reason",
        "Object (Categorical)",
        "Target (16-Class)",
        (
            "Environmental hazard behind accidents (Haze, Smog, Fog, Stubble"
            " smoke, No Accident)."
        ),
    ],
]
add_styled_table(
    "Table 5.1: Complete Feature and Target Variable Schema of aqi.csv",
    [
        "Attribute Name",
        "Data Type",
        "Analytical Role",
        "Domain Description & Value Range",
    ],
    schema_rows,
    [1.7, 1.2, 1.3, 2.2],
)

add_subtopic("5.5 Data Collection Methodology, Reliability, and Limitations")
add_body(
    "Ambient air quality observations are aggregated daily from Continuous"
    " Ambient Air Quality Monitoring Stations (CAAQMS) and manual NAMP"
    " stations managed by CPCB and State Pollution Control Boards, utilizing a"
    " sub-index maximum methodology across prominent pollutants. While CPCB"
    " monitoring provides authoritative national coverage, three limitations"
    " exist: (1) monitoring station density is uneven—most smaller towns rely"
    " on a single station (median = 1) whereas metropolitan hubs like Delhi"
    " operate up to 40 stations; (2) disease and accident labels reflect"
    " structured epidemiological/environmental severity mappings rather than"
    " individual hospital admission records; and (3) 268 duplicate rows and"
    " 100 missing sensor entries required systematic preprocessing prior to"
    " statistical inference."
)

# CHAPTER 6: TOOLS AND TECHNOLOGIES USED
add_chapter_heading("6", "TOOLS AND TECHNOLOGIES USED", new_page=True)
add_body(
    "To ensure reproducibility, clean code organization, and high-resolution"
    " visual outputs, the entire project was engineered as a modular Python"
    " software pipeline executed inside Visual Studio Code. Rather than"
    " placing all operations inside a monolithic script, each syllabus topic"
    " was isolated into an independent Python module so intermediate CSV"
    " artifacts and console diagnostics could be verified at every stage."
    " Table 6.1 summarizes the software tools, Python libraries, and modular"
    " architecture utilized."
)
tools_rows = [
    [
        "Python 3.11+",
        "Core Programming Language",
        (
            "Provides high-level scripting, regex text processing, and"
            " scientific computing support."
        ),
    ],
    [
        "Visual Studio Code (VS Code)",
        "Integrated Development Environment",
        (
            "Used for modular code authoring, integrated terminal execution,"
            " and inspecting generated PNG charts."
        ),
    ],
    [
        "Pandas (v2.x)",
        "Data Manipulation & Tabular EDA",
        (
            "Used for CSV I/O, deduplication, groupby aggregations, crosstabs,"
            " pivot tables, and datetime parsing."
        ),
    ],
    [
        "NumPy (v1.x)",
        "Numerical & Array Computation",
        (
            "Used for vectorized Z-score outlier calculations, conditional"
            " masks, and statistical transformations."
        ),
    ],
    [
        "Matplotlib (v3.x)",
        "Foundational Plotting Engine",
        (
            "Used for multi-panel subplot layouts, dual-axis time-series"
            " trends, lollipop charts, and 300 DPI exports."
        ),
    ],
    [
        "Seaborn (v0.13+)",
        "Statistical Data Visualization",
        (
            "Used for KDE histograms, box/violin plots, OLS regplots,"
            " annotated heatmaps, and multivariate pairplots."
        ),
    ],
]
add_styled_table(
    "Table 6.1: Software Environment, Libraries, and Pipeline Purpose",
    ["Tool / Library", "Category", "Specific Purpose in Project"],
    tools_rows,
    [1.8, 1.8, 2.8],
)
add_subtopic("6.1 Modular Pipeline Architecture")
add_body(
    "The codebase is structured into two cleanly separated suites: (1) an"
    " 11-script Data Preprocessing and Statistical EDA Suite"
    " (01_initial_exploration.py through"
    " 11_bivariate_and_multivariate_relationships.py) orchestrated by"
    " run_all_pipeline.py, and (2) an 8-script Syllabus Data Visualization"
    " Suite (viz_01_univariate_numeric_targets.py through"
    " viz_08_multivariate_correlation_and_pairplots.py) orchestrated by"
    " run_all_visualizations.py."
)

# CHAPTER 7: DATA PREPROCESSING AND PREPARATION
add_chapter_heading("7", "DATA PREPROCESSING AND PREPARATION", new_page=True)
add_body(
    "Rigorous data preprocessing was conducted across seven sequential Python"
    " scripts prior to exploratory visualization. Below is a detailed"
    " breakdown of each preprocessing stage, accompanied by implementation code"
    " snippets and before-and-after comparison tables."
)
add_subtopic("7.1 Removing Empty Columns and Exact Duplicate Records")
add_body(
    "In 02_deduplication_and_empty_cols.py, the dataset was first checked for"
    " completely empty columns using dropna(axis=1, how='all'). Next, exact"
    " row-level duplication was audited via df.duplicated().sum(), identifying"
    " 268 exact duplicate records (1.73% of raw rows). Removing these"
    " duplicates via drop_duplicates(keep='first') reduced the dataset from"
    " 15,500 rows to 15,232 unique records."
)
add_code_block(
    (
        "Implementation Snippet 7.1: Deduplication & Empty Column Removal"
        " (02_deduplication_and_empty_cols.py)"
    ),
    """
df = df.dropna(axis=1, how="all")
duplicate_count = df.duplicated().sum()          # Detected 268 exact duplicates
df_cleaned = df.drop_duplicates(keep="first").reset_index(drop=True)
print("Dataset shape after removing duplicates:", df_cleaned.shape)  # (15232, 11)
""",
)
add_subtopic("7.2 Handling Inconsistent Text Entries and Structural Nulls")
add_body(
    "In 03_text_cleaning_and_replacing.py, regular expressions were applied"
    " across all string columns to strip leading and trailing whitespace"
    " (^\\s+|\\s+$), collapse multiple internal spaces, and standardize comma"
    " delimiters in prominent_pollutants (e.g., converting 'PM2.5, PM10' to"
    " 'PM2.5,PM10'). Crucially, cross-tabulation revealed that the 6,200 nulls"
    " in disease occurred exclusively on Good and Satisfactory air quality"
    " days, while the 8,826 nulls in reason occurred exclusively when"
    " accidents == 0. Rather than dropping these rows or imputing false"
    " illnesses, they were explicitly encoded as 'No Disease' and 'No"
    " Accident'."
)
add_code_block(
    (
        "Implementation Snippet 7.2: Text Cleaning & Structural Value"
        " Replacement (03_text_cleaning_and_replacing.py)"
    ),
    """
for col in text_columns:
    df[col] = df[col].replace(r"^\\s+|\\s+$", "", regex=True).replace(r"\\s+", " ", regex=True)
df["prominent_pollutants"] = df["prominent_pollutants"].replace(r"\\s*,\\s*", ",", regex=True)

df["disease"] = df["disease"].fillna("No Disease")
df["reason"] = df["reason"].fillna("No Accident")
""",
)
add_subtopic("7.3 Missing Value Audit and Domain-Aware Imputation")
add_body(
    "Following deduplication and structural replacement,"
    " 04_missing_data_analysis_and_imputation.py identified exactly 100"
    " remaining missing entries (~0.66%) in each of six core columns: date,"
    " state, area, number_of_monitoring_stations, prominent_pollutants, and"
    " aqi_value. To preserve domain consistency, missing aqi_value entries"
    " were imputed using the median of their corresponding air_quality_status"
    " group; number_of_monitoring_stations was imputed hierarchically using"
    " area-level and state-level medians; prominent_pollutants was imputed"
    " using state-level mode; missing state values were recovered via an"
    " area-to-state lookup dictionary; and missing dates were"
    " continuity-filled via forward/backward fill. Table 7.1 presents the"
    " complete missing value audit before and after preprocessing."
)
missing_rows = [
    [
        "date",
        "100 (0.65%)",
        "0 (0.00%)",
        "Forward/backward chronological fill (ffill/bfill)",
    ],
    [
        "state",
        "100 (0.65%)",
        "0 (0.00%)",
        "Mapped from known area -> state dictionary; fallback 'Unknown'",
    ],
    [
        "area",
        "100 (0.65%)",
        "0 (0.00%)",
        "Filled with explicit category 'Unknown'",
    ],
    [
        "number_of_monitoring_stations",
        "100 (0.65%)",
        "0 (0.00%)",
        "Hierarchical median by area, then state, then global median",
    ],
    [
        "prominent_pollutants",
        "100 (0.65%)",
        "0 (0.00%)",
        "State-wise statistical mode, fallback global mode ('PM2.5')",
    ],
    [
        "aqi_value",
        "100 (0.65%)",
        "0 (0.00%)",
        "Group median conditioned on air_quality_status",
    ],
    [
        "air_quality_status",
        "0 (0.00%)",
        "0 (0.00%)",
        "Complete — no imputation required",
    ],
    [
        "balanced_aqi_class",
        "0 (0.00%)",
        "0 (0.00%)",
        "Complete — no imputation required",
    ],
    [
        "disease",
        "6,200 (40.00%)",
        "0 (0.00%)",
        "Structural NaN replaced with 'No Disease'",
    ],
    ["accidents", "0 (0.00%)", "0 (0.00%)", "Complete — no imputation required"],
    [
        "reason",
        "8,826 (56.94%)",
        "0 (0.00%)",
        "Structural NaN replaced with 'No Accident'",
    ],
]
add_styled_table(
    "Table 7.1: Missing Data Audit Before and After Preprocessing",
    [
        "Column Name",
        "Raw Missing (%)",
        "Clean Missing (%)",
        "Imputation / Resolution Method",
    ],
    missing_rows,
    [1.7, 1.1, 1.1, 2.5],
)

add_subtopic(
    "7.4 Data Type Correction, Feature Derivation, and Outlier Flagging"
)
add_body(
    "In 05_format_revisioning.py, the date string was parsed using"
    " format='%d-%m-%Y' into datetime64[ns] with zero invalid dates, while"
    " number_of_monitoring_stations and accidents were enforced as int64 and"
    " aqi_value as float64. Subsequently,"
    " 06_data_derivation_and_feature_engineering.py and"
    " 07_discretization_and_binning.py engineered 22 new analytical columns:"
    " temporal features (year, month, month_name, day, day_of_week, quarter,"
    " is_weekend, Indian meteorological season), pollutant complexity metrics"
    " (pollutant_count and binary flags for PM2.5, PM10, NO2, SO2, CO, O3,"
    " NH3), binary target flags (has_disease, has_accident), aqi_per_station,"
    " and discretized intervals (aqi_category, aqi_quartile,"
    " accident_severity, station_coverage_tier). Finally,"
    " 08_outlier_and_distribution_analysis.py evaluated IQR (1.5*IQR) and"
    " Z-score (|Z| > 3) thresholds, flagging valid extreme events (such as"
    " Delhi's 40 monitoring stations and severe winter smog spikes) without"
    " discarding genuine environmental observations. Table 7.2 contrasts the"
    " dataset before and after full preprocessing."
)
comp_rows = [
    ["Total Records (Rows)", "15,500", "15,232 (268 exact duplicates removed)"],
    [
        "Total Attributes (Columns)",
        "11",
        "33 (11 base + 22 engineered & flag features)",
    ],
    [
        "Total Missing Cells",
        "15,626 (including structural NaNs)",
        "0 (100% complete analytical table)",
    ],
    ["Exact Duplicate Rows", "268", "0"],
    [
        "Date Column Data Type",
        "object (DD-MM-YYYY string)",
        "datetime64[ns] (01-Apr-2022 to 30-Apr-2025)",
    ],
    [
        "Target Variables Ready",
        "Raw mixed strings & floats",
        "6 standardized targets + 2 binary indicators",
    ],
]
add_styled_table(
    "Table 7.2: Dataset Integrity Comparison — Before vs. After Cleaning",
    [
        "Dataset Metric",
        "Before Cleaning (Raw aqi.csv)",
        "After Cleaning & Feature Engineering",
    ],
    comp_rows,
    [2.0, 2.1, 2.3],
)

# CHAPTER 8: EXPLORATORY DATA ANALYSIS AND DATA VISUALISATION
add_chapter_heading(
    "8", "EXPLORATORY DATA ANALYSIS AND DATA VISUALISATION", new_page=True
)
add_body(
    "Exploratory Data Analysis was conducted across four analytical"
    " tiers—Descriptive Statistical Summary, Univariate Analysis, Bivariate"
    " Analysis, and Multivariate Analysis—directly addressing all ten project"
    " objectives across the six target variables."
)

add_subtopic("8.1 Descriptive Statistical Summary")
add_body(
    "Table 8.1 summarizes the parametric and non-parametric statistical metrics"
    " computed in 08_outlier_and_distribution_analysis.py for the primary"
    " numerical variables. The continuous target aqi_value spans from 10.00 to"
    " 500.00 with a mean of 168.74, a median of 136.00, and moderate positive"
    " skewness (0.48), reflecting a right tail of severe winter pollution"
    " episodes. In contrast, accidents exhibits strong right skewness (2.12)"
    " with a median and mode of 0.00 against a mean of 1.92 (range 0 to 15),"
    " confirming a zero-inflated count distribution where 56.94% of days"
    " experience zero accidents."
)
stat_rows = [
    [
        "aqi_value (Target)",
        "168.74",
        "136.00",
        "50.00",
        "114.92",
        "10.00",
        "500.00",
        "0.48",
    ],
    [
        "accidents (Target)",
        "1.92",
        "0.00",
        "0.00",
        "3.26",
        "0.00",
        "15.00",
        "2.12",
    ],
    [
        "number_of_monitoring_stations",
        "2.04",
        "1.00",
        "1.00",
        "4.09",
        "1.00",
        "40.00",
        "7.14",
    ],
    ["pollutant_count", "1.11", "1.00", "1.00", "0.35", "1.00", "4.00", "3.23"],
]
add_styled_table(
    "Table 8.1: Descriptive Statistical Summary of Numerical Variables (N ="
    " 15,232)",
    [
        "Variable Name",
        "Mean",
        "Median",
        "Mode",
        "Std. Dev.",
        "Min",
        "Max",
        "Skewness",
    ],
    stat_rows,
    [1.8, 0.65, 0.65, 0.65, 0.75, 0.6, 0.6, 0.7],
)

add_subtopic("8.2 Univariate Analysis of Numerical and Categorical Targets")
add_code_block(
    (
        "Implementation Snippet 8.1: Univariate KDE Histograms & Box Plots"
        " (viz_01_univariate_numeric_targets.py)"
    ),
    """
sns.histplot(df[col], kde=True, bins=30, color=color, ax=axes[row_idx, 0])
axes[row_idx, 0].axvline(df[col].mean(), color="black", linestyle="--", label=f"Mean: {df[col].mean():.2f}")
sns.boxplot(x=df[col], color=color, ax=axes[row_idx, 1])
""",
)
add_figure(
    fig1_path,
    (
        "Figure 1: Univariate Distributions of Continuous & Count Target"
        " Variables (aqi_value and accidents)"
    ),
    width_in=6.1,
)
add_body("Visual Interpretation of Figure 1:", bold_prefix="1. ")
add_bullet(
    (
        "Combining Kernel Density Estimation (KDE) histograms with IQR box"
        " plots reveals both multi-modal density peaks and quartile"
        " spread/outliers simultaneously."
    ),
    bold_prefix="Why Selected: ",
)
add_bullet(
    (
        "aqi_value displays a multi-modal distribution with a primary peak"
        " around 45–60 (Good/Satisfactory) and secondary humps around 210–230"
        " and 310–330, with zero IQR outliers because the interquartile range"
        " spans 61 to 264. Conversely, accidents is heavily concentrated at 0,"
        " with values above 7 flagged as upper-tail IQR outliers."
    ),
    bold_prefix="Pattern Observed: ",
)
add_bullet(
    (
        "While air quality spans the entire CPCB spectrum fairly broadly,"
        " high-casualty accident days (8 to 15 accidents) represent acute tail"
        " events concentrated during extreme visibility drops."
    ),
    bold_prefix="Meaningful Conclusion: ",
)

add_figure(
    fig2_path,
    (
        "Figure 2: Categorical Target Distributions (Air Quality Status and"
        " Associated Disease Outcomes)"
    ),
    width_in=6.2,
)
add_body("Visual Interpretation of Figure 2 & Table 8.2:", bold_prefix="2. ")
add_bullet(
    (
        "Horizontal annotated count plots clearly compare class frequencies and"
        " exact percentages across multi-class categorical targets."
    ),
    bold_prefix="Why Selected: ",
)
add_bullet(
    (
        "As shown in Figure 2 and quantified in Table 8.2, air_quality_status"
        " is nearly uniform across Good (19.70%), Satisfactory (19.71%),"
        " Moderate (20.02%), Poor (20.26%), and Very Poor (18.45%), while"
        " Severe accounts for 1.85% (282 days). In balanced_aqi_class, merging"
        " Very Poor and Severe produces five balanced classes (~3,000–3,093"
        " rows each). For disease, 39.41% of records have 'No Disease', while"
        " 60.59% exhibit pollution-linked conditions."
    ),
    bold_prefix="Pattern Observed: ",
)
add_bullet(
    (
        "balanced_aqi_class eliminates class-imbalance bias for multi-class"
        " machine learning classifiers, whereas Severe AQI days—though rare at"
        " 1.85%—correspond directly to life-threatening cardiovascular events"
        " (Ischaemic Heart Disease)."
    ),
    bold_prefix="Meaningful Conclusion: ",
)

cat_rows = [
    ["Good", "3,000 (19.70%)", "No Disease", "6,003 (39.41%)", "0.00"],
    [
        "Satisfactory",
        "3,003 (19.71%)",
        "No Disease",
        "(Combined above)",
        "0.00",
    ],
    ["Moderate", "3,050 (20.02%)", "Asthma", "3,050 (20.02%)", "0.51"],
    ["Poor", "3,086 (20.26%)", "Bronchitis", "3,086 (20.26%)", "2.48"],
    ["Very Poor", "2,811 (18.45%)", "COPD", "2,811 (18.45%)", "5.77"],
    [
        "Severe",
        "282 (1.85%)",
        "Ischaemic Heart Disease",
        "282 (1.85%)",
        "9.45",
    ],
]
add_styled_table(
    (
        "Table 8.2: Categorical Target Mapping — Air Quality Status, Disease,"
        " and Mean Accidents"
    ),
    [
        "Air Quality Status",
        "Count (%)",
        "Mapped Disease Outcome",
        "Disease Count (%)",
        "Mean Accidents",
    ],
    cat_rows,
    [1.3, 1.25, 1.55, 1.25, 1.05],
)

add_subtopic(
    "8.3 Bivariate Analysis: Cross-Target Escalation, Seasonality, and"
    " Regional Burden"
)
add_code_block(
    (
        "Implementation Snippet 8.2: Bivariate Regression & Category Comparison"
        " (viz_03 & viz_04)"
    ),
    """
sns.regplot(data=df.sample(2500, random_state=42), x="aqi_value", y="accidents",
            line_kws={"color": "#c0392b", "linewidth": 2.2}, ax=axes[0])
sns.boxplot(data=df, x="disease", y="accidents", order=dis_order, palette="YlOrRd", ax=axes[1])
""",
)
add_figure(
    fig3_path,
    (
        "Figure 3: Bivariate Analysis — Linear Escalation of Accidents with AQI"
        " Value and Disease Severity"
    ),
    width_in=6.2,
)
add_body("Visual Interpretation of Figure 3:", bold_prefix="3. ")
add_bullet(
    (
        "An OLS regression scatter plot quantifies the continuous slope"
        " between aqi_value and accidents, while grouped box plots compare"
        " accident distributions across clinical disease categories."
    ),
    bold_prefix="Why Selected: ",
)
add_bullet(
    (
        "Accidents remain near zero below AQI 100, then climb steeply above AQI"
        " 200 (r = 0.745). Across disease categories, median accidents rise"
        " monotonically from 0 (No Disease and Asthma) to 2 (Bronchitis), 5"
        " (COPD), and 10 (Ischaemic Heart Disease)."
    ),
    bold_prefix="Pattern Observed: ",
)
add_bullet(
    (
        "Severe air pollution acts as a dual compound hazard—days triggering"
        " COPD and Ischaemic Heart Disease simultaneously experience the"
        " highest highway accident casualties."
    ),
    bold_prefix="Meaningful Conclusion: ",
)

add_figure(
    fig4_path,
    (
        "Figure 4: Dual-Axis Monthly Seasonal Trajectory of Mean AQI Value and"
        " Mean Daily Accidents"
    ),
    width_in=6.1,
)
add_body("Visual Interpretation of Figure 4:", bold_prefix="4. ")
add_bullet(
    (
        "A dual-axis chronological line plot overlays two different"
        " measurement scales (AQI 0–300 vs. Accidents 0–4) across all twelve"
        " calendar months."
    ),
    bold_prefix="Why Selected: ",
)
add_bullet(
    (
        "Both metrics follow an unmistakable U-shaped seasonal curve. Monsoon"
        " washout from July to September suppresses mean AQI to 61.51–66.41"
        " and mean accidents to 0.09–0.12. Beginning in October (post-monsoon),"
        " AQI surges sharply to peak in November (251.52), December (237.64),"
        " and January (241.31), mirrored by peak daily accidents of 3.88, 3.79,"
        " and 3.57."
    ),
    bold_prefix="Pattern Observed: ",
)
add_bullet(
    (
        "Temperature inversions, stagnant winter winds, and post-harvest"
        " stubble burning create a predictable three-month emergency window"
        " (November–January) requiring pre-deployed medical and traffic safety"
        " interventions."
    ),
    bold_prefix="Meaningful Conclusion: ",
)

add_figure(
    fig5_path,
    (
        "Figure 5: Top 10 Most Polluted Indian States Ranked by Mean AQI Value"
        " and Mean Accidents"
    ),
    width_in=6.2,
)
add_body("Visual Interpretation of Figure 5 & Table 8.3:", bold_prefix="5. ")
add_bullet(
    (
        "Side-by-side horizontal bar charts enable direct visual benchmarking"
        " of regional air pollution against regional accident rates."
    ),
    bold_prefix="Why Selected: ",
)
add_bullet(
    (
        "As detailed in Figure 5 and Table 8.3, Delhi exhibits the highest"
        " average AQI (302.51) and highest mean accidents (9.38/day, 1,670"
        " total accidents), followed by Bihar (mean AQI 256.50, 9,411 total"
        " accidents) and Haryana (mean AQI 217.35, 5,765 total accidents)."
        " Conversely, Mizoram (38.40) and Karnataka (61.92) maintain clean air"
        " and near-zero pollution-related accidents."
    ),
    bold_prefix="Pattern Observed: ",
)
add_bullet(
    (
        "Air pollution and visibility-linked accident burdens are heavily"
        " concentrated in the landlocked Indo-Gangetic Plain, whereas coastal"
        " and northeastern states benefit from stronger atmospheric dispersion."
    ),
    bold_prefix="Meaningful Conclusion: ",
)

state_comp_rows = [
    ["Delhi (Top 1)", "178", "302.51", "1,670 (9.38/day)", "96.07%"],
    ["Bihar (Top 2)", "2,262", "256.50", "9,411 (4.16/day)", "86.38%"],
    [
        "Himachal Pradesh (Top 3)",
        "84",
        "229.83",
        "47 (0.56/day)",
        "88.10%",
    ],
    ["Haryana (Top 4)", "1,755", "217.35", "5,765 (3.28/day)", "79.20%"],
    ["Jharkhand (Top 5)", "57", "213.46", "98 (1.72/day)", "89.47%"],
    ["Karnataka (Clean)", "1,191", "61.92", "34 (0.03/day)", "12.01%"],
    ["Sikkim (Clean)", "44", "55.16", "1 (0.02/day)", "11.36%"],
    ["Mizoram (Cleanest)", "55", "38.40", "1 (0.02/day)", "5.45%"],
]
add_styled_table(
    (
        "Table 8.3: Regional Comparison — High-Burden States vs. Clean-Air"
        " States (Min. 30 Records)"
    ),
    [
        "State / UT",
        "Records",
        "Mean AQI",
        "Total Accidents (Mean)",
        "Disease Incidence Rate",
    ],
    state_comp_rows,
    [1.6, 0.8, 1.0, 1.6, 1.4],
)

add_subtopic(
    "8.4 Multivariate Analysis: Correlation Matrices and Seasonal Hazard"
    " Heatmaps"
)
add_code_block(
    (
        "Implementation Snippet 8.3: Masked Correlation & Cross-Tabulation"
        " Heatmaps (viz_08 & viz_05)"
    ),
    """
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=axes[0])
ct = pd.crosstab(df["reason"], df["season"]).loc[top_reasons]
sns.heatmap(ct, annot=True, fmt="d", cmap="YlGnBu", ax=axes[1])
""",
)
add_figure(
    fig6_path,
    (
        "Figure 6: Multivariate Pearson Correlation Matrix (Left) and Top 8"
        " Accident Reasons by Season (Right)"
    ),
    width_in=6.2,
)
add_body("Visual Interpretation of Figure 6 & Table 8.4:", bold_prefix="6. ")
add_bullet(
    (
        "A lower-triangle masked correlation heatmap eliminates redundant"
        " mirror cells while highlighting multi-variable linear dependencies,"
        " paired with a contingency heatmap linking categorical causes to"
        " seasons."
    ),
    bold_prefix="Why Selected: ",
)
add_bullet(
    (
        "In Figure 6 (left) and Table 8.4, aqi_value correlates strongly with"
        " has_accident (r = 0.799), has_disease (r = 0.789), and numeric"
        " accidents (r = 0.745), while monitoring station count correlates"
        " positively with accidents (r = 0.247) because dense station networks"
        " are deployed in high-traffic metropolitan cities. In Figure 6"
        " (right), Winter dominates smog (926 days), fog (627 days), and biomass"
        " burning smoke (577 days), whereas Stubble burning smoke (444 days)"
        " occurs exclusively in Post-Monsoon (October–November)."
    ),
    bold_prefix="Pattern Observed: ",
)
add_bullet(
    (
        "Different environmental hazards require season-specific policy"
        " levers—agricultural crop-residue management in Post-Monsoon versus"
        " urban vehicular/industrial emission curbs and anti-fog highway"
        " beacons in Winter."
    ),
    bold_prefix="Meaningful Conclusion: ",
)

corr_table_rows = [
    ["aqi_value", "1.000", "0.745", "0.789", "0.799", "0.113", "-0.083"],
    ["accidents", "0.745", "1.000", "0.472", "0.668", "0.247", "-0.022"],
    ["has_disease", "0.789", "0.472", "1.000", "0.694", "0.077", "-0.051"],
    ["has_accident", "0.799", "0.668", "0.694", "1.000", "0.104", "-0.056"],
    [
        "monitoring_stations",
        "0.113",
        "0.247",
        "0.077",
        "0.104",
        "1.000",
        "0.295",
    ],
    [
        "pollutant_count",
        "-0.083",
        "-0.022",
        "-0.051",
        "-0.056",
        "0.295",
        "1.000",
    ],
]
add_styled_table(
    (
        "Table 8.4: Pearson Correlation Matrix Across Numeric Targets and"
        " Engineered Features"
    ),
    [
        "Variable",
        "AQI Value",
        "Accidents",
        "Has Disease",
        "Has Accident",
        "Stations",
        "Pollutant Cnt",
    ],
    corr_table_rows,
    [1.3, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85],
)

# CHAPTER 9: SDG REPORT
add_chapter_heading(
    "9", "SDG (SUSTAINABLE DEVELOPMENT GOAL) REPORT", new_page=True
)
add_body(
    "The empirical insights derived from our multi-target analysis directly"
    " support three interconnected United Nations Sustainable Development"
    " Goals (SDGs), translating environmental telemetry into actionable social"
    " and infrastructure priorities:"
)
add_subtopic("9.1 SDG 3: Good Health and Well-Being (Targets 3.6 and 3.9)")
add_body(
    "SDG Target 3.9 aims to substantially reduce deaths and illnesses from"
    " hazardous chemicals and air pollution, while Target 3.6 seeks to halve"
    " global deaths and injuries from road traffic accidents. Our analysis"
    " demonstrates that 60.59% of recorded station-days in India exceed"
    " Satisfactory air quality thresholds, directly triggering respiratory"
    " and cardiovascular conditions (3,050 Asthma days, 3,086 Bronchitis days,"
    " 2,811 COPD days, and 282 Ischaemic Heart Disease days). Furthermore,"
    " because daily traffic accidents correlate at r = 0.745 with AQI levels,"
    " integrating CPCB air quality alerts with hospital emergency preparedness"
    " and highway fog/smog speed advisories directly advances both Target 3.6"
    " and Target 3.9 simultaneously."
)
add_subtopic("9.2 SDG 11: Sustainable Cities and Communities (Target 11.6)")
add_body(
    "SDG Target 11.6 focuses on reducing the adverse per capita environmental"
    " impact of cities, paying special attention to air quality and municipal"
    " waste management. Our state and city rankings pinpoint severe urban"
    " hotspots—such as Delhi (mean AQI 302.51) and urban clusters across Bihar"
    " (mean AQI 256.50) and Haryana (mean AQI 217.35)—where garbage/biomass"
    " burning smoke (848 accident days), road and construction dust (385"
    " days), and vehicle exhaust haze (365 days) degrade urban livability."
    " Deploying automated dust suppression at construction sites and enforcing"
    " municipal solid-waste burning bans directly addresses Target 11.6."
)
add_subtopic("9.3 SDG 13: Climate Action (Target 13.1)")
add_body(
    "SDG Target 13.1 emphasizes strengthening resilience and adaptive capacity"
    " to climate-related hazards. Meteorological seasonality governs"
    " pollution dispersion: winter boundary-layer inversions trap particulate"
    " matter and dense fog, elevating mean AQI fourfold compared to monsoon"
    " months (251.52 in November vs. 61.51 in August). Incorporating seasonal"
    " meteorological forecasts into adaptive graded-response action plans"
    " (GRAP) builds institutional resilience against recurring winter"
    " air-quality emergencies."
)

# CHAPTER 10: CONCLUSION
add_chapter_heading("10", "CONCLUSION", new_page=True)
add_subtopic("10.1 Summary of Significant Trends, Relationships, and Anomalies")
add_bullet(
    (
        "Numerical aqi_value exhibits a strong positive linear correlation with"
        " daily accident counts (r = 0.745), binary accident occurrence (r ="
        " 0.799), and binary disease incidence (r = 0.789)."
    ),
    bold_prefix="1. Strong Multi-Target Coupling: ",
)
add_bullet(
    (
        "Air quality categories map cleanly onto health"
        " outcomes—Good/Satisfactory days (39.41%) produce zero"
        " pollution-linked illnesses, whereas Moderate, Poor, Very Poor, and"
        " Severe days escalate from Asthma and Bronchitis to COPD and Ischaemic"
        " Heart Disease."
    ),
    bold_prefix="2. Deterministic Clinical Thresholds: ",
)
add_bullet(
    (
        "Air quality and accident risk peak sharply between November and"
        " January (mean AQI 237.64–251.52; mean accidents 3.57–3.88/day) and"
        " reach annual lows during the July–September monsoon (mean AQI"
        " 61.51–66.41; mean accidents 0.09–0.12/day)."
    ),
    bold_prefix="3. Pronounced Seasonal Cycle: ",
)
add_bullet(
    (
        "Delhi recorded the highest mean AQI (302.51) and daily accident rate"
        " (9.38), while Bihar logged the highest cumulative accident volume"
        " (9,411 across 2,262 records). Notably, Himachal Pradesh showed high"
        " average AQI (229.83) but low accident rates (0.56/day), illustrating"
        " how terrain and traffic density moderate visibility-accident"
        " conversion."
    ),
    bold_prefix="4. Regional Extremes & Anomalies: ",
)

add_subtopic("10.2 Real-World Applications and Key Learnings")
add_body(
    "A critical methodological learning from this project is that structural"
    " nulls (such as missing disease on clean-air days or missing accident"
    " reasons on zero-accident days) must be domain-encoded rather than"
    " blindly dropped or statistically imputed, as naive imputation would"
    " distort class distributions. In real-world deployment, the insights"
    " from this pipeline can power integrated smart-city dashboards that issue"
    " simultaneous respiratory advisories to hospitals and low-visibility"
    " routing alerts to highway patrol units whenever AQI crosses the Poor"
    " threshold (> 200)."
)
add_subtopic("10.3 Limitations and Future Scope")
add_bullet(
    (
        "Many non-metropolitan cities rely on a single monitoring station"
        " (median = 1), which may not capture intra-city micro-climate"
        " variations; additionally, accident counts reflect environmental"
        " visibility triggers without controlling for hourly traffic volume."
    ),
    bold_prefix="Dataset Limitations: ",
)
add_bullet(
    (
        "In the next phase, the leakage-free feature matrix X and multi-target"
        " dictionary Y generated in Step 11 will be used to train machine"
        " learning models—specifically Random Forest / XGBoost Regressors for"
        " predicting aqi_value, Poisson/Zero-Inflated Regressors for accidents,"
        " and Multi-Class Classifiers for balanced_aqi_class, disease, and"
        " accident reason—deployed via an interactive Streamlit web dashboard."
    ),
    bold_prefix="Future Scope: ",
)

# CHAPTER 11: REFERENCES
add_chapter_heading("11", "REFERENCES", new_page=True)
refs = [
    (
        "[1] Central Pollution Control Board (CPCB), Ministry of Environment,"
        ' Forest and Climate Change, Government of India, "National Air Quality'
        ' Index (NAQI) Portal & Daily Bulletins," https://airquality.cpcb.gov.in/'
    ),
    (
        '[2] Open Government Data (OGD) Platform India, "Real-Time Air Quality'
        ' Index from Various Locations in India," https://data.gov.in/'
    ),
    (
        '[3] World Health Organization (WHO), "WHO Global Air Quality'
        " Guidelines: Particulate Matter (PM2.5 and PM10), Ozone, Nitrogen"
        ' Dioxide, Sulfur Dioxide and Carbon Monoxide," Geneva, 2021.'
    ),
    (
        "[4] United Nations Department of Economic and Social Affairs,"
        ' "Sustainable Development Goals (SDG 3, SDG 11, and SDG 13) Targets'
        ' and Indicators," https://sdgs.un.org/goals'
    ),
    (
        '[5] McKinney, W., "Data Structures for Statistical Computing in'
        ' Python (Pandas Library)," Proceedings of the 9th Python in Science'
        " Conference, pp. 56–61, 2010."
    ),
    (
        '[6] Waskom, M. L., "Seaborn: Statistical Data Visualization," Journal'
        " of Open Source Software, vol. 6, no. 60, p. 3021, 2021."
    ),
    (
        '[7] Hunter, J. D., "Matplotlib: A 2D Graphics Environment," Computing'
        " in Science & Engineering, vol. 9, no. 3, pp. 90–95, 2007."
    ),
    (
        "[8] Project Source Code Repository (Modular Python EDA & Visualization"
        " Pipeline): [Insert Your GitHub Repository Link Here, e.g.,"
        " https://github.com/username/indian-aqi-multi-target-eda]"
    ),
]
for ref in refs:
  p_ref = doc.add_paragraph()
  p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
  p_ref.paragraph_format.left_indent = Inches(0.35)
  p_ref.paragraph_format.first_line_indent = Inches(-0.35)
  p_ref.paragraph_format.line_spacing = 1.25
  p_ref.paragraph_format.space_after = Pt(8)
  r = p_ref.add_run(ref)
  r.font.name = "Times New Roman"
  r.font.size = Pt(12)

output_docx = os.path.join(folder, "AAT_Project_Report_AQI_MultiTarget_EDA.docx")
doc.save(output_docx)
print(f"\n[DONE] Saved editable Word report directly to: {output_docx}")