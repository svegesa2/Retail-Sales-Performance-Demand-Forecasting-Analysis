"""
Generate synthetic relational data for BI analytics pipeline.
Run once to populate data/raw/ with customers, products, transactions.
"""
import os
import random
from datetime import datetime, timedelta
import pandas as pd

random.seed(42)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

REGIONS = ["North", "South", "East", "West", "Central"]
SEGMENTS = ["Enterprise", "SMB", "Consumer"]
AGE_GROUPS = ["18-24", "25-34", "35-44", "45-54", "55+"]
CATEGORIES = ["Electronics", "Clothing", "Accessories", "Home", "Sports", "Food"]
CHANNELS = ["online", "store"]

def generate_customers(n=2000):
    rows = []
    start = datetime(2020, 1, 1)
    end = datetime(2024, 6, 1)
    for i in range(1, n + 1):
        signup = start + timedelta(days=random.randint(0, (end - start).days))
        rows.append({
            "customer_id": f"C{i:05d}",
            "signup_date": signup.strftime("%Y-%m-%d"),
            "region": random.choice(REGIONS),
            "segment": random.choice(SEGMENTS),
            "age_group": random.choice(AGE_GROUPS),
        })
    return pd.DataFrame(rows)

def generate_products(n=150):
    rows = []
    for i in range(1, n + 1):
        category = random.choice(CATEGORIES)
        unit_price = round(random.uniform(10, 500), 2)
        cost_price = round(unit_price * random.uniform(0.4, 0.85), 2)
        rows.append({
            "product_id": f"P{i:04d}",
            "category": category,
            "unit_price": unit_price,
            "cost_price": cost_price,
        })
    return pd.DataFrame(rows)

def generate_transactions(n=25000, customer_ids=None, product_ids=None):
    rows = []
    start = datetime(2022, 1, 1)
    end = datetime(2024, 10, 31)
    for i in range(1, n + 1):
        t_date = start + timedelta(days=random.randint(0, (end - start).days))
        customer_id = random.choice(customer_ids)
        product_id = random.choice(product_ids)
        quantity = random.randint(1, 5)
        discount = round(random.choice([0, 0, 0, 0.05, 0.1, 0.15, 0.2]), 2)
        channel = random.choice(CHANNELS)
        rows.append({
            "transaction_id": f"T{i:06d}",
            "customer_id": customer_id,
            "product_id": product_id,
            "quantity": quantity,
            "transaction_date": t_date.strftime("%Y-%m-%d"),
            "discount": discount,
            "channel": channel,
        })
    return pd.DataFrame(rows)

if __name__ == "__main__":
    print("Generating customers...")
    customers = generate_customers()
    customers.to_csv(os.path.join(RAW_DIR, "customers.csv"), index=False)
    print("Generating products...")
    products = generate_products()
    products.to_csv(os.path.join(RAW_DIR, "products.csv"), index=False)
    print("Generating transactions...")
    transactions = generate_transactions(
        customer_ids=customers["customer_id"].tolist(),
        product_ids=products["product_id"].tolist(),
    )
    transactions.to_csv(os.path.join(RAW_DIR, "transactions.csv"), index=False)
    print(f"Done. Raw data saved to {RAW_DIR}")
