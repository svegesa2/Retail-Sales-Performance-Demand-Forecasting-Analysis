# Retail Sales Performance & Demand Forecasting Analysis

Enterprise BI pipeline for **revenue**, **profit**, **customer value**, and **operational** KPIs. End-to-end flow: raw data → cleaning → SQL KPI engineering → advanced analysis → outputs for a BI dashboard and executive insights.

## Goal

- Clear revenue and profit trends  
- Regional performance comparison  
- Customer segmentation (high vs low value)  
- Growth rate tracking  
- Executive-level dashboard (Power BI / Tableau)

## Pipeline Overview

```
Raw Data (data/raw/)
    → Data Cleaning & Modeling (scripts/data_preparation.py, sql/schema.sql)
    → data/cleaned/
    → KPI Engineering SQL (sql/kpi_analysis.sql, scripts/run_kpi_sql.py)
    → outputs/ (kpis.csv, revenue_by_region.csv, customer_segmentation.csv, monthly_growth.csv)
    → Advanced Analysis (scripts/analysis.py)
    → outputs/ (channel_performance, region_margins, cohort, etc.)
    → BI Dashboard (Power BI / Tableau) + docs/EXECUTIVE_INSIGHTS.md
```

## Setup

```bash
# Optional: create venv
python -m venv venv
# Windows: venv\Scripts\activate

pip install pandas
```

No DB server required: SQL runs on SQLite (created from cleaned CSVs).

## Data

- **Raw CSVs** in `data/raw/`: `customers.csv`, `products.csv`, `transactions.csv`.
- To **generate synthetic data** (if missing):  
  `python scripts/generate_raw_data.py`
- Schema: `sql/schema.sql` (customers, products, transactions with revenue/profit).

## How to Run

**Full pipeline (recommended):**

```bash
python run_pipeline.py
```

This will:

1. Ensure raw data exists (generates if not).
2. Clean and model data → `data/cleaned/`.
3. Run KPI SQL and export → `outputs/kpis.csv`, `revenue_by_region.csv`, `customer_segmentation.csv`, `monthly_growth.csv`.
4. Run advanced analysis → `outputs/channel_performance.csv`, `region_margins.csv`, etc.

**Step by step:**

```bash
python scripts/generate_raw_data.py   # only if you need raw data
python scripts/data_preparation.py    # clean → data/cleaned/
python scripts/run_kpi_sql.py        # KPIs → outputs/
python scripts/analysis.py            # segmentation, regional risk, channel, cohort → outputs/
```

## Outputs (for BI Dashboard)

| File | Use |
|------|-----|
| `outputs/kpis.csv` | Executive overview: total revenue, gross profit, margin %, active customers, AOV, repeat rate |
| `outputs/monthly_growth.csv` | Revenue growth % by month |
| `outputs/revenue_by_region.csv` | Revenue and contribution % by region |
| `outputs/customer_segmentation.csv` | High / Mid / Low value segments |
| `outputs/channel_performance.csv` | Online vs Store revenue and margin |
| `outputs/region_margins.csv` | Profit margin by region |
| `outputs/regional_risk_summary.txt` | Declining revenue and low-margin regions |
| `outputs/cohort_analysis.csv` | Cohort by signup month |

## Dashboard Pages (Power BI / Tableau)

1. **Executive Overview** — Total Revenue, Profit Margin %, Revenue Growth %, Active Customers, AOV.  
2. **Regional Performance** — Revenue by region, margin by region, Top 5 / Bottom 5.  
3. **Customer Analytics** — Revenue by segment, repeat purchase rate, CLV/value distribution.  
4. **Product Performance** — Top categories, low-margin products, discount impact.

Connect your BI tool to the `outputs/` folder (and optionally `data/cleaned/`). Keep the look corporate and consistent.

## Insights & Recommendations

See **`docs/EXECUTIVE_INSIGHTS.md`** for:

- Revenue and margin insights  
- Regional risk (declining revenue, low-margin zones)  
- Customer value and loyalty recommendations  
- Channel and product/category recommendations  
- How to use outputs in the dashboard  

## Tech Stack

- **SQL**: SQLite, CTEs, window functions (LAG, NTILE), GROUP BY, CASE  
- **Python**: pandas (cleaning, analysis)  
- **BI**: Power BI or Tableau (connect to `outputs/`)  

## Summary

- **Problem**: No centralized visibility into revenue, profit, and customer value.
- **Approach**: Relational model → SQL KPI engineering → customer segmentation → growth and margin analysis → executive BI dashboard.
- **Tech**: SQL (CTEs, windows), Python (pandas), Power BI.
- **Outcome**: Regional margin gaps, top 20% driving most revenue, discount-driven profitability issues surfaced for action.
