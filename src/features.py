"""Feature engineering: turn raw monthly columns into risk signals a credit analyst would use."""
import numpy as np
import pandas as pd

from src.data import BILL_COLS, PAID_COLS, PAY_STATUS_COLS


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    limit = df["credit_limit"].replace(0, np.nan)

    # Utilisation: how much of the credit limit is used. High utilisation = higher risk.
    df["utilisation_latest"] = (df["bill_sep"] / limit).clip(-1, 5)
    df["utilisation_avg"] = (df[BILL_COLS].mean(axis=1) / limit).clip(-1, 5)

    # Repayment ratio: what share of last month's bill was actually paid.
    bills = df[BILL_COLS[1:]].to_numpy()          # bill from the previous month
    paid = df[PAID_COLS[:-1]].to_numpy()          # payment made this month for it
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(bills > 0, paid / bills, 1.0)
    df["repay_ratio_avg"] = np.clip(ratio, 0, 2).mean(axis=1)

    # Delinquency history: pay_* >= 1 means the payment was that many months late.
    status = df[PAY_STATUS_COLS]
    df["months_late"] = (status >= 1).sum(axis=1)
    df["max_months_late"] = status.max(axis=1).clip(lower=0)
    df["late_latest"] = (df["pay_sep"] >= 1).astype(int)

    # Trend: is the balance growing? (latest bill minus bill 6 months ago, scaled by limit)
    df["bill_trend"] = ((df["bill_sep"] - df["bill_apr"]) / limit).clip(-5, 5)
    return df


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in ("id", "default")]
