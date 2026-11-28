"""Fit an interpretable logistic scorecard and evaluate its out-of-time holdout."""

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import ROOT, connect, write

FEATURES = ["fico", "dti", "log_income", "log_requested_amount"]


def fit_scorecard(cohort):
    train = cohort.loc[cohort.cohort_year.lt(2015)]
    valid = cohort.loc[cohort.cohort_year.eq(2015)]
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=300, random_state=42))
    model.fit(train[FEATURES], train.charged_off)
    predicted = model.predict_proba(valid[FEATURES])[:, 1]
    actual = valid.charged_off
    baseline = float(train.charged_off.mean())
    result = pd.DataFrame([{
        "train_years": "2012–2014", "holdout_year": 2015, "train_loans": len(train),
        "holdout_loans": len(valid), "holdout_charge_off_rate": float(actual.mean()),
        "mean_predicted_rate": float(predicted.mean()), "roc_auc": roc_auc_score(actual, predicted),
        "average_precision": average_precision_score(actual, predicted),
        "brier_score": brier_score_loss(actual, predicted),
        "constant_brier_score": float(((actual - baseline) ** 2).mean()),
    }])
    weight = model.named_steps["logisticregression"].coef_[0]
    return result, pd.DataFrame({"feature": FEATURES, "log_odds_per_training_sd": weight})


def main():
    query = (ROOT / "sql" / "18_scorecard_cohorts.sql").read_text(encoding="utf-8")
    with connect() as connection:
        cohort = connection.execute(query).df()
    result, weights = fit_scorecard(cohort)
    write(weights, "scorecard_coefficients")
    write(result, "scorecard_validation")
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
