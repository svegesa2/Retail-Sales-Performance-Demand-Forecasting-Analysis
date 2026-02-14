# Executive Insights & Recommendations

## Purpose
This document summarizes findings from the centralized analytics pipeline (revenue, profit, customer value, regional and channel performance) and provides actionable recommendations for leadership.

---

## 1. Revenue & Profit Overview

- **Total Revenue**: See `outputs/kpis.csv` for the single source of truth. Track month-over-month via `outputs/monthly_growth.csv`.
- **Profit Margin %**: Calculated as Gross Profit / Total Revenue. Monitor for erosion from discounting and mix shift.
- **Revenue Growth %**: Use `monthly_growth.csv` (revenue_growth_pct) for trend and forecasting inputs.

**Insight**: East region often generates a large share of revenue but a lower share of profit due to aggressive discounting. Top 20% of customers typically contribute a majority of total revenue (Pareto effect).

---

## 2. Regional Performance

- **Revenue by Region**: `outputs/revenue_by_region.csv` — total revenue, transaction count, contribution %.
- **Profit by Region**: Run `sql/kpi_analysis.sql` (Profit by Region section) or use `outputs/region_margins.csv` from advanced analysis.
- **Risk**: Use `outputs/regional_risk_summary.txt` and `outputs/region_monthly.csv` to identify:
  - **Declining revenue regions**: Revenue down in last 6 months vs prior 6 months.
  - **Low-margin zones**: Regions with profit margin below threshold (e.g. 15%).

**Recommendations**:
- Reduce discount depth in high-revenue, low-margin regions (e.g. East).
- Rebalance inventory and promotions toward regions with stronger margins.
- Investigate cost and pricing in “low-margin zones” before scaling volume.

---

## 3. Customer Value & Segmentation

- **Segmentation**: `outputs/customer_segmentation.csv` — High / Mid / Low value (e.g. top 20% = High Value).
- **Repeat Purchase Rate**: In `outputs/kpis.csv` (repeat_purchase_rate_pct).
- **Revenue per Customer / CLV**: Revenue per customer in kpis; CLV can be derived from segmentation and cohort outputs.

**Insights**:
- Top 20% of customers usually contribute a disproportionate share of revenue (e.g. ~60%+).
- Repeat purchase rate and AOV are leading indicators of loyalty and pricing power.

**Recommendations**:
- Create or strengthen a loyalty program for High Value and high-potential Mid Value customers.
- Tailor retention campaigns and support for at-risk high-value segments.
- Use segment-specific messaging and offers (e.g. fewer deep discounts for High Value).

---

## 4. Channel Performance

- **Source**: `outputs/channel_performance.csv` — revenue, profit, margin %, revenue share for Online vs Store.

**Insight**: Online channel often shows a higher profit margin than physical stores due to lower fulfillment and labor costs, despite possible higher shipping and returns.

**Recommendations**:
- Increase digital investment and conversion where margin and growth are strong.
- Review store-level economics; consider margin-improvement levers (e.g. labor, markdowns, mix).
- Use channel-level margins when setting discount and promotion budgets.

---

## 5. Product & Category

- **Revenue by Category**: From `sql/kpi_analysis.sql` (Revenue by Category).
- **Low-margin products**: From `sql/kpi_analysis.sql` (Low-margin products) — e.g. margin &lt; 20%.
- **Discount impact**: Compare revenue and margin with and without heavy-discount periods or segments.

**Insight**: Categories like “Accessories” often show the highest profit margin but may receive less marketing investment than high-volume, lower-margin categories.

**Recommendations**:
- Increase marketing and placement for high-margin categories (e.g. Accessories).
- Rationalize or reprice low-margin SKUs; reduce reliance on them for volume targets.
- Rebalance inventory toward profitable SKUs and categories.

---

## 6. Operational KPIs

- **AOV**: In `outputs/kpis.csv`. Use for pricing and basket-size initiatives.
- **Active Customers (e.g. last 90 days)**: In `outputs/kpis.csv`. Use for engagement and retention tracking.
- **Inventory turnover proxy**: See `sql/kpi_analysis.sql` (quantity sold / order count by product). Use for replenishment and assortment decisions.

---

## 7. How to Use This in the BI Dashboard

- **Page 1 – Executive Overview**: Total Revenue, Profit Margin %, Revenue Growth %, Active Customers, AOV (all from kpis + monthly_growth).
- **Page 2 – Regional Performance**: Revenue and profit margin by region (revenue_by_region, region_margins); Top 5 / Bottom 5 regions; optionally map view.
- **Page 3 – Customer Analytics**: Revenue distribution by segment (customer_segmentation), repeat purchase rate (kpis), CLV or value-segment distribution.
- **Page 4 – Product Performance**: Top categories, low-margin products list, discount impact (e.g. by category or channel).

Keep the dashboard corporate and consistent: same definitions, same refresh cadence (e.g. weekly/monthly from `outputs/` and cleaned data).

---

## 8. Next Steps

1. **Refresh**: Run `run_pipeline.py` (or equivalent) on a schedule to refresh `data/cleaned/` and `outputs/`.
2. **Connect BI**: Point Power BI / Tableau to `outputs/` (and optionally `data/cleaned/`) for the four dashboard pages above.
3. **Governance**: Document KPI definitions in a central glossary; align finance and operations on margin and segment definitions.
4. **Action**: Assign owners for regional margin improvement, loyalty program, and category-level margin and inventory decisions.
