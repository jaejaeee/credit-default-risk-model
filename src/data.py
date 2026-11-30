"""Load and clean the UCI 'Default of Credit Card Clients' dataset (Taiwan, 2005).

30,000 customers, 23 features, target = did the customer default next month.
Source: https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "default of credit card clients.xls"
CLEAN_FILE = ROOT / "data" / "credit_clean.csv"

PAY_STATUS_COLS = ["pay_sep", "pay_aug", "pay_jul", "pay_jun", "pay_may", "pay_apr"]
BILL_COLS = ["bill_sep", "bill_aug", "bill_jul", "bill_jun", "bill_may", "bill_apr"]
PAID_COLS = ["paid_sep", "paid_aug", "paid_jul", "paid_jun", "paid_may", "paid_apr"]
TARGET = "default"


def load_raw(path: Path = RAW_FILE) -> pd.DataFrame:
    # The first row of the Excel file is a second header (X1, X2, ...), so skip it.
    return pd.read_excel(path, header=1)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Give columns readable names and fix undocumented category codes."""
    df = df.rename(columns={
        "ID": "id", "LIMIT_BAL": "credit_limit", "SEX": "sex", "EDUCATION": "education",
        "MARRIAGE": "marriage", "AGE": "age",
        "PAY_0": "pay_sep", "PAY_2": "pay_aug", "PAY_3": "pay_jul",
        "PAY_4": "pay_jun", "PAY_5": "pay_may", "PAY_6": "pay_apr",
        **{f"BILL_AMT{i}": c for i, c in enumerate(BILL_COLS, 1)},
        **{f"PAY_AMT{i}": c for i, c in enumerate(PAID_COLS, 1)},
        "default payment next month": TARGET,
    })
    # Education: 1=graduate school, 2=university, 3=high school, 4=others.
    # Codes 0, 5, 6 are not documented, so group them into "others".
    df["education"] = df["education"].replace({0: 4, 5: 4, 6: 4})
    # Marriage: 1=married, 2=single, 3=others. Code 0 is undocumented.
    df["marriage"] = df["marriage"].replace({0: 3})
    return df


def load_clean() -> pd.DataFrame:
    if not CLEAN_FILE.exists():
        clean(load_raw()).to_csv(CLEAN_FILE, index=False)
    return pd.read_csv(CLEAN_FILE)


if __name__ == "__main__":
    data = load_clean()
    print(data.shape)
    print(f"Default rate: {data[TARGET].mean():.1%}")
