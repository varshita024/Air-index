# Exploratory Data Analysis and Visualization of Air Quality, Health and Road Accidents in India

AAT project for **Data Exploration and Visualization (23CS5PCDEV)**, Department of Computer Science and Engineering, B. M. S. College of Engineering, Bengaluru (2026-27).

## Overview

This project cleans, explores and visualises daily air quality records from India, along with the disease, accident count and accident reason recorded against each entry. It studies how the Air Quality Index (AQI) varies by season, region and pollutant, and how it is associated with these outcomes.

## Dataset

| Item | Details |
|---|---|
| File | `aqi.csv` |
| Raw size | 15,500 rows × 11 columns |
| After removing duplicates | 15,232 rows |
| Coverage | 32 States and Union Territories |
| Period | 1 April 2022 to 30 April 2025 |

**Columns:** `date`, `state`, `area`, `number_of_monitoring_stations`, `prominent_pollutants`, `aqi_value`, `air_quality_status`, `balanced_aqi_class`, `disease`, `accidents`, `reason`

## Key Findings

- Mean AQI is highest in winter (226.2) and lowest in the monsoon (77.7).
- November is the most polluted month (251.5) and August the cleanest (61.5).
- Delhi (302.5) and Bihar (256.5) have the highest mean AQI; Mizoram (38.4) has the lowest.
- AQI and accident count are strongly associated (Pearson 0.745, Spearman 0.822).
- Records with PM2.5 as a prominent pollutant have a much higher mean AQI (237.0) than those without it (104.7).

![Monthly trends](charts/06a_monthly_multi_target_trends.png)

![Correlation heatmaps](charts/08a_correlation_heatmaps.png)

## Limitations

- The `disease` column follows the AQI category exactly, so it is **not** medical evidence.
- AQI classes are largely balanced, so their shares do not show real-world frequencies.
- The source of the accident data is not documented.
- Correlation does not show that pollution causes accidents.

## Tools

Python 3, pandas, NumPy, Matplotlib, Seaborn

## Project Structure

| Files | Purpose |
|---|---|
| `01_*.py` to `03_*.py` | Initial exploration, deduplication, text cleaning |
| `04_*.py` to `05_*.py` | Missing value imputation, data type formatting |
| `06_*.py` to `08_*.py` | Feature engineering, binning, outlier analysis |
| `09_*.py` to `11_*.py` | Aggregation, target variable and relationship analysis |
| `viz_01_*.py` to `viz_08_*.py` | Visualisations |
| `run_all_visualizations.py` | Runs all visualisation scripts |
| `charts/` | Saved chart images |
| `aqi_step*.csv` | Output of each preparation step |
| `agg_*.csv`, `rel_*.csv`, `report_*.csv` | Summary and analysis tables |

## How to Run

1. Install the libraries:

   ```bash
   pip install pandas numpy matplotlib seaborn
   ```

2. Run the processing scripts in numerical order:

   ```bash
   python 01_initial_exploration.py
   python 02_deduplication_and_empty_cols.py
   python 03_text_cleaning_and_replacing.py
   python 04_missing_data_analysis_and_imputation.py
   python 05_format_revisioning.py
   python 06_data_derivation_and_feature_engineering.py
   python 07_discretization_and_binning.py
   python 08_outlier_and_distribution_analysis.py
   python 09_data_aggregation.py
   python 10_target_variable_analysis.py
   python 11_bivariate_and_multivariate_relationships.py
   ```

3. Generate the charts:

   ```bash
   python run_all_visualizations.py
   ```

## Team

| Name | USN |
|---|---|
| Nallanagulagari Varshita | 1BF24CS188 |
| Rakshita KR | 1BF24CS243 |
| Rakshita Patil | 1BF24CS244 |

**Guide:** Prof. Arpitha, Assistant Professor, BMSCE
