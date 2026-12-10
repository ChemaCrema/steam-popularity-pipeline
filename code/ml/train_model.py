import joblib
import pandas as pd
from pathlib import Path
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_validate

# Only information that does not depend on reviews or audience size.
# The label comes from "positive", so review counts (and owners) must not be inputs.
FEATURES = ["price", "initial_price", "discount"]
TARGET = "is_popular"
N_SPLITS = 5
METRICS = ["balanced_accuracy", "roc_auc"]


def main():
    df = pd.read_csv("data/silver/steam_clean.csv")
    X = df[FEATURES]
    y = df[TARGET]

    Path("code/ml").mkdir(parents=True, exist_ok=True)
    Path("data/gold").mkdir(parents=True, exist_ok=True)

    baseline = DummyClassifier(strategy="most_frequent")

    if y.nunique() < 2 or y.value_counts().min() < N_SPLITS:
        model = baseline
        report = ["model=DummyClassifier", "reason=Not enough examples of each class"]
    else:
        model = RandomForestClassifier(
            max_depth=3, class_weight="balanced", random_state=42
        )
        cv = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=42)
        report = ["model=RandomForestClassifier", f"cv_folds={N_SPLITS}"]

        for name, estimator in [("model", model), ("baseline", baseline)]:
            scores = cross_validate(estimator, X, y, cv=cv, scoring=METRICS)
            for metric in METRICS:
                values = scores[f"test_{metric}"]
                report.append(
                    f"{name}_{metric}={values.mean():.3f} +/- {values.std():.3f}"
                )

    model.fit(X, y)
    joblib.dump(model, "code/ml/steam_popularity_model.pkl")

    text = "\n".join(report) + "\n"
    Path("data/gold/model_metrics.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
