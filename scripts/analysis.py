"""
Step 3: Advanced Analysis
- Customer segmentation (High / Mid / Low value)
- Regional risk: declining revenue regions, low-margin zones
- Channel performance: Online vs Store revenue and profit
- Optional: cohort analysis by signup_date
"""
import os
import pandas as pd
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_data():
    trans = pd.read_csv(os.path.join(CLEANED_DIR, "transactions.csv"))
    trans["transaction_date"] = pd.to_datetime(trans["transaction_date"])
    customers = pd.read_csv(os.path.join(CLEANED_DIR, "customers.csv"))
    products = pd.read_csv(os.path.join(CLEANED_DIR, "products.csv"))
    return trans, customers, products


def customer_segmentation(trans: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """Segment: High (top 20% revenue), Mid, Low value."""
    rev = trans.groupby("customer_id").agg(
        total_revenue=("revenue", "sum"),
        order_count=("transaction_id", "nunique"),
    ).reset_index()
    rev["revenue_pct_rank"] = rev["total_revenue"].rank(pct=True, ascending=False)
    rev["value_segment"] = rev["revenue_pct_rank"].apply(
        lambda x: "High Value" if x <= 0.2 else ("Mid Value" if x <= 0.6 else "Low Value")
    )
    seg = rev.merge(customers, on="customer_id", how="left")
    return seg


def regional_risk_analysis(trans: pd.DataFrame, customers: pd.DataFrame) -> dict:
    """Identify declining revenue regions and low-margin zones."""
    trans = trans.merge(customers[["customer_id", "region"]], on="customer_id")
    trans["month"] = trans["transaction_date"].dt.to_period("M")

    # Revenue by region and month
    region_month = trans.groupby(["region", "month"]).agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
    ).reset_index()
    region_month["margin_pct"] = (
        100.0 * region_month["profit"] / region_month["revenue"].replace(0, float("nan"))
    ).round(2)

    # Last 6 months vs previous 6 months by region (growth)
    region_month["month_dt"] = region_month["month"].apply(lambda p: p.to_timestamp())
    max_dt = region_month["month_dt"].max()
    recent = region_month[region_month["month_dt"] >= max_dt - pd.DateOffset(months=6)]
    prior = region_month[
        (region_month["month_dt"] >= max_dt - pd.DateOffset(months=12))
        & (region_month["month_dt"] < max_dt - pd.DateOffset(months=6))
    ]
    recent_rev = recent.groupby("region")["revenue"].sum()
    prior_rev = prior.groupby("region")["revenue"].sum()
    growth = (recent_rev - prior_rev) / prior_rev.replace(0, float("nan"))
    declining_regions = growth[growth < 0].index.tolist()

    # Low-margin zones (region-level margin)
    region_agg = trans.groupby("region").agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
    )
    region_agg["margin_pct"] = (
        100.0 * region_agg["profit"] / region_agg["revenue"].replace(0, float("nan"))
    ).round(2)
    low_margin_threshold = 15
    low_margin_regions = region_agg[
        region_agg["margin_pct"] < low_margin_threshold
    ].index.tolist()

    return {
        "declining_revenue_regions": declining_regions,
        "low_margin_regions": low_margin_regions,
        "region_margins": region_agg.reset_index(),
        "region_monthly": region_month,
    }


def channel_performance(trans: pd.DataFrame) -> pd.DataFrame:
    """Compare Online vs Store: revenue and profit."""
    ch = trans.groupby("channel").agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        transactions=("transaction_id", "nunique"),
    ).reset_index()
    ch["margin_pct"] = (100.0 * ch["profit"] / ch["revenue"].replace(0, float("nan"))).round(
        2
    )
    ch["revenue_share_pct"] = (
        100.0 * ch["revenue"] / ch["revenue"].sum()
    ).round(2)
    return ch


def cohort_analysis(trans: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """Cohort by signup_date (e.g. signup month) and revenue retention."""
    customers = customers.copy()
    customers["signup_date"] = pd.to_datetime(customers["signup_date"])
    customers["cohort"] = customers["signup_date"].dt.to_period("M")
    trans = trans.merge(customers[["customer_id", "cohort"]], on="customer_id")
    trans["transaction_month"] = trans["transaction_date"].dt.to_period("M")

    cohort_rev = (
        trans.groupby(["cohort", "transaction_month"])
        .agg(revenue=("revenue", "sum"), customers=("customer_id", "nunique"))
        .reset_index()
    )
    return cohort_rev


def main():
    print("Loading cleaned data...")
    trans, customers, products = load_data()

    # 1) Customer segmentation (reinforce SQL output)
    seg = customer_segmentation(trans, customers)
    seg.to_csv(os.path.join(OUTPUT_DIR, "customer_segmentation_analysis.csv"), index=False)
    print("Wrote outputs/customer_segmentation_analysis.csv")

    # 2) Regional risk
    risk = regional_risk_analysis(trans, customers)
    risk["region_margins"].to_csv(
        os.path.join(OUTPUT_DIR, "region_margins.csv"), index=False
    )
    risk["region_monthly"].to_csv(
        os.path.join(OUTPUT_DIR, "region_monthly.csv"), index=False
    )
    with open(os.path.join(OUTPUT_DIR, "regional_risk_summary.txt"), "w") as f:
        f.write("Declining revenue regions (last 6m vs prior 6m): ")
        f.write(", ".join(risk["declining_revenue_regions"]) or "None\n")
        f.write("\nLow-margin regions (margin < 15%): ")
        f.write(", ".join(risk["low_margin_regions"]) or "None\n")
    print("Wrote outputs/region_margins.csv, region_monthly.csv, regional_risk_summary.txt")

    # 3) Channel performance
    ch = channel_performance(trans)
    ch.to_csv(os.path.join(OUTPUT_DIR, "channel_performance.csv"), index=False)
    print("Wrote outputs/channel_performance.csv")

    # 4) Cohort
    cohort = cohort_analysis(trans, customers)
    cohort.to_csv(os.path.join(OUTPUT_DIR, "cohort_analysis.csv"), index=False)
    print("Wrote outputs/cohort_analysis.csv")

    print("Advanced analysis complete.")


if __name__ == "__main__":
    main()
