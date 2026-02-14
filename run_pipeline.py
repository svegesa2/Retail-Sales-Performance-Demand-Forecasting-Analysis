"""
Centralized analytics pipeline runner.
Order: 1) Generate raw (optional) 2) Clean 3) KPI SQL export 4) Advanced analysis.
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")


def step(msg, fn):
    print(f"\n--- {msg} ---")
    fn()
    print("OK.")


def ensure_raw():
    if not os.path.exists(os.path.join(RAW_DIR, "transactions.csv")):
        from scripts.generate_raw_data import main as gen
        gen()
    else:
        print("Raw data present; skipping generation.")


def clean():
    from scripts.data_preparation import main as prep
    prep()


def kpi():
    from scripts.run_kpi_sql import main as kpi_main
    kpi_main()


def analysis():
    from scripts.analysis import main as analysis_main
    analysis_main()


if __name__ == "__main__":
    step("1. Ensure raw data", ensure_raw)
    step("2. Data cleaning & modeling", clean)
    step("3. KPI engineering (SQL export)", kpi)
    step("4. Advanced analysis", analysis)
    print("\nPipeline complete. Check data/cleaned/, outputs/, and docs/EXECUTIVE_INSIGHTS.md")
