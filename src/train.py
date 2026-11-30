"""Train and evaluate probability-of-default (PD) models.

Steps
1. Split data into train (60%) / validation (20%) / test (20%), keeping the default rate equal.
2. Baseline: logistic regression (the classic, explainable credit scorecard model).
3. Challenger: XGBoost gradient boosting, tuned with cross-validation.
4. Evaluate with banking metrics: ROC-AUC, Gini, KS statistic.
5. Pick the approval threshold that minimises expected loss (chosen on validation, reported on test).
6. Save charts to reports/figures and numbers to reports/metrics.json.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from src.data import ROOT, TARGET, load_clean
from src.features import add_features, feature_columns

FIG = ROOT / "reports" / "figures"
SEED = 42

# Business assumption for the threshold: approving a customer who later defaults costs
# about 5x more than rejecting a good customer (lost interest income). Change to test.
COST_FALSE_NEGATIVE = 5.0   # we predicted "no default" but they defaulted
COST_FALSE_POSITIVE = 1.0   # we predicted "default" and rejected a good customer


def ks_statistic(y_true, y_score) -> float:
    """KS = max gap between the cumulative score distributions of defaulters and non-defaulters."""
    fpr, tpr, _ = roc_curve(y_true, y_score)
    return float(np.max(tpr - fpr))


def expected_cost(y_true, y_score, threshold) -> float:
    pred = (y_score >= threshold).astype(int)
    fn = np.sum((pred == 0) & (y_true == 1))
    fp = np.sum((pred == 1) & (y_true == 0))
    return float((fn * COST_FALSE_NEGATIVE + fp * COST_FALSE_POSITIVE) / len(y_true))


def best_threshold(y_true, y_score) -> float:
    grid = np.linspace(0.05, 0.95, 181)
    costs = [expected_cost(y_true, y_score, t) for t in grid]
    return float(grid[int(np.argmin(costs))])


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    df = add_features(load_clean())
    X, y = df[feature_columns(df)], df[TARGET]

    X_train, X_tmp, y_train, y_tmp = train_test_split(X, y, test_size=0.4, stratify=y, random_state=SEED)
    X_val, X_test, y_val, y_test = train_test_split(X_tmp, y_tmp, test_size=0.5, stratify=y_tmp, random_state=SEED)
    print(f"train {len(X_train)}, validation {len(X_val)}, test {len(X_test)}")

    # --- Baseline: logistic regression (needs scaled inputs) ---
    logreg = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced"))
    logreg.fit(X_train, y_train)

    # --- Challenger: XGBoost with randomised hyper-parameter search ---
    search = RandomizedSearchCV(
        XGBClassifier(eval_metric="auc", random_state=SEED, n_jobs=1, tree_method="hist"),
        param_distributions={
            "n_estimators": [200, 300, 400, 600],
            "max_depth": [3, 4, 5, 6],
            "learning_rate": [0.02, 0.03, 0.05, 0.1],
            "subsample": [0.7, 0.8, 1.0],
            "colsample_bytree": [0.6, 0.8, 1.0],
            "min_child_weight": [1, 5, 10],
        },
        n_iter=20, scoring="roc_auc", cv=3, random_state=SEED, n_jobs=-1,
    )
    search.fit(X_train, y_train)
    xgb = search.best_estimator_
    print("best XGBoost params:", search.best_params_)

    results = {}
    scores_test = {}
    for name, model in [("logistic_regression", logreg), ("xgboost", xgb)]:
        p_test = model.predict_proba(X_test)[:, 1]
        scores_test[name] = p_test
        auc = roc_auc_score(y_test, p_test)
        results[name] = {"roc_auc": round(auc, 4), "gini": round(2 * auc - 1, 4),
                         "ks": round(ks_statistic(y_test, p_test), 4)}
        print(name, results[name])

    # --- Threshold chosen on VALIDATION data (never tune on the test set) ---
    p_val = xgb.predict_proba(X_val)[:, 1]
    thr = best_threshold(y_val.to_numpy(), p_val)
    p_test = scores_test["xgboost"]
    cost_default = expected_cost(y_test.to_numpy(), p_test, 0.5)
    cost_best = expected_cost(y_test.to_numpy(), p_test, thr)
    results["threshold"] = {
        "chosen_threshold": round(thr, 3),
        "expected_cost_at_0.5": round(cost_default, 4),
        "expected_cost_at_chosen": round(cost_best, 4),
        "cost_reduction_pct": round(100 * (1 - cost_best / cost_default), 1),
        "assumption": f"false negative cost {COST_FALSE_NEGATIVE}, false positive cost {COST_FALSE_POSITIVE}",
    }
    results["test_default_rate"] = round(float(y_test.mean()), 4)
    print(results["threshold"])

    # --- Charts ---
    plt.figure(figsize=(6, 5))
    for name, p in scores_test.items():
        fpr, tpr, _ = roc_curve(y_test, p)
        plt.plot(fpr, tpr, label=f"{name} (AUC {results[name]['roc_auc']:.3f})")
    plt.plot([0, 1], [0, 1], "k--", lw=1)
    plt.xlabel("False positive rate"); plt.ylabel("True positive rate"); plt.title("ROC curve (test set)")
    plt.legend(); plt.tight_layout(); plt.savefig(FIG / "roc_curve.png", dpi=150); plt.close()

    imp = pd.Series(xgb.feature_importances_, index=X.columns).sort_values().tail(15)
    plt.figure(figsize=(6, 5)); imp.plot.barh(color="#1f4e79")
    plt.title("Top 15 features (XGBoost gain)"); plt.tight_layout()
    plt.savefig(FIG / "feature_importance.png", dpi=150); plt.close()

    frac_pos, mean_pred = calibration_curve(y_test, p_test, n_bins=10)
    plt.figure(figsize=(6, 5)); plt.plot(mean_pred, frac_pos, "o-", label="XGBoost")
    plt.plot([0, 1], [0, 1], "k--", lw=1, label="perfect")
    plt.xlabel("Predicted PD"); plt.ylabel("Observed default rate"); plt.title("Calibration (test set)")
    plt.legend(); plt.tight_layout(); plt.savefig(FIG / "calibration.png", dpi=150); plt.close()

    grid = np.linspace(0.05, 0.95, 91)
    plt.figure(figsize=(6, 4))
    plt.plot(grid, [expected_cost(y_test.to_numpy(), p_test, t) for t in grid])
    plt.axvline(thr, color="red", ls="--", label=f"chosen {thr:.2f}")
    plt.axvline(0.5, color="grey", ls=":", label="default 0.50")
    plt.xlabel("Approval threshold (reject if PD above)"); plt.ylabel("Expected cost per customer")
    plt.title("Choosing the cut-off by expected loss"); plt.legend(); plt.tight_layout()
    plt.savefig(FIG / "threshold_cost.png", dpi=150); plt.close()

    (ROOT / "reports" / "metrics.json").write_text(json.dumps(results, indent=2))
    print("Saved reports/metrics.json and figures")


if __name__ == "__main__":
    main()
