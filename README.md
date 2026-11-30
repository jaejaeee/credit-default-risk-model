# Credit Card Default Risk Model

Predicts the **probability of default (PD)** for credit card customers, and turns it into an
**approve or reject cut-off** chosen by expected loss instead of the usual 0.5.

**Stack:** Python, SQL (DuckDB), pandas, scikit-learn, XGBoost, Matplotlib, pytest

## Results (held-out test set, 6,000 customers)

| Model | ROC-AUC | Gini | KS |
|---|---|---|---|
| Logistic regression (baseline) | 0.770 | 0.540 | 0.422 |
| **XGBoost (tuned)** | **0.792** | **0.584** | **0.447** |

**Cost-based cut-off:** reject if PD > 0.155. This reduces expected cost per customer by
**26.9%** vs the default 0.5 cut-off (0.740 → 0.541),
assuming a missed default costs 5× a rejected good customer.

![ROC curve](reports/figures/roc_curve.png)

## What the project does

1. **SQL exploratory analysis** ([`sql/eda_queries.sql`](sql/eda_queries.sql)): default rates by repayment
   status, credit limit, utilisation, education and age. Results are in [`reports/sql_results.md`](reports/sql_results.md).
   - Customers 2 months late in the latest month default **69%** of the time, vs **13%** for those who paid on time.
   - Customers with a limit under 50k default at **36%**, vs **14%** for limits above 300k.
2. **Data cleaning** ([`src/data.py`](src/data.py)): readable column names; undocumented education and marriage codes grouped into "others".
3. **Feature engineering** ([`src/features.py`](src/features.py)): utilisation, repayment ratio, number of late months,
   worst delinquency and balance trend.
4. **Modelling** ([`src/train.py`](src/train.py)): 60/20/20 stratified train/validation/test split.
   - Logistic regression baseline (the classic scorecard model).
   - XGBoost challenger, tuned with 3-fold randomised search.
   - Evaluated with the banking metrics ROC-AUC, Gini and KS, plus a calibration plot.
5. **Business decision**: the cut-off that minimises expected cost, assuming a missed default costs 5x a wrongly
   rejected good customer. It is chosen on the validation set and reported on the test set.
6. **Tests** ([`tests/`](tests)): feature logic and metric functions checked on hand-calculated cases.

| Feature importance | Cut-off vs expected cost |
|---|---|
| ![](reports/figures/feature_importance.png) | ![](reports/figures/threshold_cost.png) |

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# download the data (about 5 MB)
curl -L -o data/d.zip "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
unzip data/d.zip -d data && rm data/d.zip

python -m src.sql_eda     # SQL analysis   -> reports/sql_results.md
python -m src.train       # models, metrics -> reports/metrics.json, reports/figures/
python -m pytest -q       # tests
```

## Limitations and next steps

- The data is from Taiwan in 2005, so a production model would need recent, local data and out-of-time validation.
- `sex`, `age` and `marriage` are included for analysis, but real lending models must be checked for fairness and regulatory compliance.
- Next steps: monotonic constraints, SHAP explanations per decision, and a PD × LGD × EAD expected-loss view.

## Data

Yeh, I. C. (2009). *Default of Credit Card Clients* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H (CC BY 4.0)
