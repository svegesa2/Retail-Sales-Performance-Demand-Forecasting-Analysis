# BI Dashboard Setup — Power BI or Tableau

Use the CSV files in the **`outputs/`** folder as your data sources. Run **`python run_pipeline.py`** first so all files are up to date.

---

## Data sources (all in `outputs/`)

| File | Use for |
|------|--------|
| `kpis.csv` | Executive KPIs: total revenue, gross profit, margin %, active customers, AOV, repeat rate |
| `monthly_growth.csv` | Revenue trend and month-over-month growth % |
| `revenue_by_region.csv` | Revenue and contribution % by region |
| `region_margins.csv` | Profit and margin % by region |
| `customer_segmentation.csv` | Customer value segments (High / Mid / Low) and revenue by customer |
| `channel_performance.csv` | Online vs Store revenue, profit, margin |
| `revenue_by_category.csv` | Revenue by product category |
| `low_margin_products.csv` | Products with margin &lt; 20% |
| `region_monthly.csv` | Optional: regional revenue/margin over time |
| `cohort_analysis.csv` | Optional: cohort by signup month |

---

## Option A — Power BI

### 1. Connect to your data
1. Open Power BI Desktop.
2. **Get data** → **Text/CSV**.
3. Browse to your project folder and open `outputs/`.
4. Select the CSVs you need (or connect to the folder and combine). For a full dashboard, import at least:  
   `kpis.csv`, `monthly_growth.csv`, `revenue_by_region.csv`, `region_margins.csv`, `customer_segmentation.csv`, `channel_performance.csv`, `revenue_by_category.csv`, `low_margin_products.csv`.
5. In Power Query, set column types (e.g. Decimal for revenue/profit/margin, Date for month if you parse it).
6. **Load** (or Transform then Load).

### 2. Relationships (optional)
- Link **revenue_by_region** and **region_margins** on **region** if you use both on the same page.
- No strict need for a star schema; many pages can use a single table.

### 3. Build the four pages

**Page 1 — Executive Overview**
- **KPI cards**: From `kpis.csv` — Total Revenue, Gross Profit, Profit Margin %, Active Customers (90d), AOV, Repeat Purchase Rate %.
- **Line chart**: X = month (from `monthly_growth.csv`), Y = revenue; optional second axis or separate card for Revenue Growth % (latest month).

**Page 2 — Regional Performance**
- **Bar chart**: Region vs Total Revenue (from `revenue_by_region.csv`).
- **Bar chart**: Region vs Margin % (from `region_margins.csv`).
- **Table or bar**: Top 5 and Bottom 5 regions by revenue (same source, sorted).
- Optional: **Map** if you assign regions to geographic locations.

**Page 3 — Customer Analytics**
- **Bar or pie**: Revenue distribution by **value_segment** (from `customer_segmentation.csv`).
- **Cards**: Repeat purchase rate, Revenue per customer (from `kpis.csv`).
- **Bar chart**: Revenue by **segment** (Enterprise / SMB / Consumer) or **age_group** (from `customer_segmentation.csv`).

**Page 4 — Product Performance**
- **Bar chart**: Category vs Total Revenue (from `revenue_by_category.csv`).
- **Table**: Low-margin products (from `low_margin_products.csv`) — columns: product_id, category, revenue, profit, margin_pct.
- **Pie or bar**: Revenue share by category (revenue_contribution_pct from `revenue_by_category.csv`).

### 4. Theme and layout
- Apply a **built-in theme** (e.g. Executive or a dark blue/gray custom theme).
- Use a consistent font and limited color palette.
- Add a title and short subtitle per page.

### 5. Refresh
- **Home** → **Refresh**.
- If you moved the project, update the file path in **Data source settings** and refresh again.
- Re-run **`python run_pipeline.py`** whenever you want updated data, then refresh in Power BI.

---

## Option B — Tableau

### 1. Connect to your data
1. Open Tableau Desktop.
2. **Connect** → **Text file** (or **Folder** if you prefer).
3. Browse to your project **`outputs/`** folder.
4. Drag in the CSVs you need (e.g. `kpis.csv`, `monthly_growth.csv`, `revenue_by_region.csv`, `region_margins.csv`, `customer_segmentation.csv`, `channel_performance.csv`, `revenue_by_category.csv`, `low_margin_products.csv`).
5. For multiple files: use **New union** or **New relationship** (by region, etc.) as needed.
6. Set field types (e.g. Number for revenue/profit/margin, Date for month).

### 2. Build the four pages (sheets / dashboards)

**Page 1 — Executive Overview**
- **Text / KPI objects**: Pull from `kpis.csv` — Total Revenue, Gross Profit, Profit Margin %, Active Customers, AOV, Repeat Purchase Rate.
- **Line chart**: `monthly_growth.csv` — Month on columns, Revenue on rows; optional **revenue_growth_pct** as label or secondary axis.
- Combine into one **Dashboard** and label “Executive Overview”.

**Page 2 — Regional Performance**
- **Horizontal bar**: Region (from `revenue_by_region.csv`) vs Total Revenue.
- **Horizontal bar**: Region (from `region_margins.csv`) vs Margin %.
- **Table**: Same data, sorted — Top 5 / Bottom 5 regions.
- Optional: **Map** (assign region to a geographic field if you add one).
- Combine into a “Regional Performance” dashboard.

**Page 3 — Customer Analytics**
- **Bar or pie**: `customer_segmentation.csv` — value_segment (or segment / age_group) vs Sum of total_revenue.
- **KPI**: Repeat rate and revenue per customer from `kpis.csv`.
- Combine into “Customer Analytics” dashboard.

**Page 4 — Product Performance**
- **Bar chart**: `revenue_by_category.csv` — Category vs Total Revenue (or revenue_contribution_pct).
- **Table**: `low_margin_products.csv` — product_id, category, revenue, profit, margin_pct.
- Combine into “Product Performance” dashboard.

### 3. Theme and layout
- **Format** → **Workbook theme**: choose a professional theme (e.g. default or custom dark blue/gray).
- Use consistent fonts and colors across all four dashboards.

### 4. Refresh
- **Data** → **Refresh** (or refresh the extract if you use extracts).
- If the project path changes, **Data** → **Replace Data Source** and point to the new `outputs/` location.
- Run **`python run_pipeline.py`** before refreshing to get the latest CSVs.

---

## Summary

| Step | Power BI | Tableau |
|------|----------|--------|
| Connect | Get Data → Text/CSV → select files in `outputs/` | Connect → Text file → select files in `outputs/` |
| Build | 4 report pages with cards, bar/line charts, tables | 4 dashboards with KPIs, bar/line charts, tables |
| Refresh | Home → Refresh | Data → Refresh (or refresh extract) |
| New data | Run `python run_pipeline.py`, then Refresh | Same |

Your pipeline stays the same: **run the project → CSVs in `outputs/` → connect Tableau or Power BI to those files → build and refresh.**
