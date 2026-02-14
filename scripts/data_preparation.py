"""
Step 1: Data Cleaning & Modeling
- Remove duplicate transactions
- Validate: no negative revenue, price >= cost_price
- Standardize regions, parse dates
- Create derived: revenue = quantity * unit_price * (1 - discount), profit = revenue - (quantity * cost_price)
- Write cleaned tables to data/cleaned/
"""
import os
import sqlite3
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")
SQL_DIR = os.path.join(BASE_DIR, "sql")
os.makedirs(CLEANED_DIR, exist_ok=True)

# Region standardization map (handle case and common variants)
REGION_STANDARD = {
    "north": "North", "south": "South", "east": "East", "west": "West", "central": "Central",
    "NORTH": "North", "SOUTH": "South", "EAST": "East", "WEST": "West", "CENTRAL": "Central",
}


def load_raw():
    customers = pd.read_csv(os.path.join(RAW_DIR, "customers.csv"))
    products = pd.read_csv(os.path.join(RAW_DIR, "products.csv"))
    transactions = pd.read_csv(os.path.join(RAW_DIR, "transactions.csv"))
    return customers, products, transactions


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")
    df = df.dropna(subset=["signup_date"])
    df["signup_date"] = df["signup_date"].dt.strftime("%Y-%m-%d")
    df["region"] = df["region"].astype(str).str.strip().str.lower().map(
        lambda x: REGION_STANDARD.get(x, x.title() if x else "Unknown")
    )
    df["region"] = df["region"].replace("", "Unknown")
    df = df.drop_duplicates(subset=["customer_id"], keep="first")
    return df


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0)
    df["cost_price"] = pd.to_numeric(df["cost_price"], errors="coerce").fillna(0)
    # Ensure no negative and unit_price >= cost_price
    df = df[df["unit_price"] >= 0]
    df = df[df["cost_price"] >= 0]
    df = df[df["unit_price"] >= df["cost_price"]]
    df = df.drop_duplicates(subset=["product_id"], keep="first")
    return df


def clean_transactions(
    trans: pd.DataFrame, products: pd.DataFrame, customers: pd.DataFrame
) -> pd.DataFrame:
    trans = trans.drop_duplicates(subset=["transaction_id"], keep="first")
    trans["transaction_date"] = pd.to_datetime(trans["transaction_date"], errors="coerce")
    trans = trans.dropna(subset=["transaction_date"])
    trans["quantity"] = pd.to_numeric(trans["quantity"], errors="coerce").fillna(0).astype(int)
    trans = trans[trans["quantity"] > 0]
    trans["discount"] = pd.to_numeric(trans["discount"], errors="coerce").fillna(0)
    trans["discount"] = trans["discount"].clip(0, 0.99)

    # Join products for unit_price, cost_price
    trans = trans.merge(
        products[["product_id", "unit_price", "cost_price"]],
        on="product_id",
        how="inner",
    )
    trans["revenue"] = (
        trans["quantity"] * trans["unit_price"] * (1 - trans["discount"])
    ).round(2)
    trans["profit"] = (
        trans["revenue"] - trans["quantity"] * trans["cost_price"]
    ).round(2)

    # Ensure no negative revenue (sanity)
    trans = trans[trans["revenue"] >= 0]

    # Keep only transactions with valid customer_id and product_id
    valid_customers = set(customers["customer_id"])
    valid_products = set(products["product_id"])
    trans = trans[trans["customer_id"].isin(valid_customers)]
    trans = trans[trans["product_id"].isin(valid_products)]

    trans["transaction_date"] = trans["transaction_date"].dt.strftime("%Y-%m-%d")
    trans = trans.drop(columns=["unit_price", "cost_price"], errors="ignore")
    return trans


def main():
    print("Loading raw data...")
    customers, products, transactions = load_raw()

    print("Cleaning customers...")
    customers_clean = clean_customers(customers)
    print("Cleaning products...")
    products_clean = clean_products(products)
    print("Cleaning transactions...")
    transactions_clean = clean_transactions(transactions, products_clean, customers_clean)

    customers_clean.to_csv(os.path.join(CLEANED_DIR, "customers.csv"), index=False)
    products_clean.to_csv(os.path.join(CLEANED_DIR, "products.csv"), index=False)
    transactions_clean.to_csv(
        os.path.join(CLEANED_DIR, "transactions.csv"), index=False
    )

    print(f"Cleaned data saved to {CLEANED_DIR}")
    print(
        f"  customers: {len(customers_clean)}, products: {len(products_clean)}, transactions: {len(transactions_clean)}"
    )


if __name__ == "__main__":
    main()
