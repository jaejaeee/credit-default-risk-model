import numpy as np
import pandas as pd

from src.data import BILL_COLS, PAID_COLS, PAY_STATUS_COLS, clean
from src.features import add_features
from src.train import best_threshold, expected_cost, ks_statistic


def make_row(**overrides):
    row = {"id": 1, "credit_limit": 100000, "sex": 1, "education": 2, "marriage": 1, "age": 30,
           **{c: 0 for c in PAY_STATUS_COLS}, **{c: 10000 for c in BILL_COLS},
           **{c: 10000 for c in PAID_COLS}, "default": 0}
    row.update(overrides)
    return row


def test_clean_groups_unknown_codes():
    raw = pd.DataFrame({"EDUCATION": [0, 5, 6, 2], "MARRIAGE": [0, 1, 2, 3]})
    out = clean(raw)
    assert out["education"].tolist() == [4, 4, 4, 2]
    assert out["marriage"].tolist() == [3, 1, 2, 3]


def test_utilisation_and_late_counts():
    df = pd.DataFrame([make_row(bill_sep=50000, pay_sep=2, pay_aug=1)])
    out = add_features(df)
    assert out.loc[0, "utilisation_latest"] == 0.5
    assert out.loc[0, "months_late"] == 2
    assert out.loc[0, "max_months_late"] == 2
    assert out.loc[0, "late_latest"] == 1


def test_full_repayment_ratio_is_one():
    out = add_features(pd.DataFrame([make_row()]))
    assert np.isclose(out.loc[0, "repay_ratio_avg"], 1.0)


def test_metrics():
    y = np.array([0, 0, 1, 1])
    perfect = np.array([0.1, 0.2, 0.8, 0.9])
    assert ks_statistic(y, perfect) == 1.0
    assert expected_cost(y, perfect, 0.5) == 0.0
    assert 0.2 <= best_threshold(y, perfect) <= 0.8
