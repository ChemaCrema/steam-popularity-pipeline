from pathlib import Path

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from code.ml.features import FEATURES

N_SPLITS = 5


def candidates():
    return {
        "logistic_regression": make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            LogisticRegression(class_weight="balanced", max_iter=2000),
        ),
        "random_forest": make_pipeline(
            SimpleImputer(strategy="median"),
            RandomForestClassifier(
                n_estimators=300, min_samples_leaf=5,
                class_weight="balanced", random_state=42,
            ),
        ),
        "gradient_boosting": HistGradientBoostingClassifier(
            max_depth=3, learning_rate=0.05, class_weight="balanced", random_state=42
        ),
    }


def main():
    df = pd.read_csv("data/silver/steam_clean.csv")
    X = df[FEATURES].astype(float)
    y = df["is_popular"]

    Path("code/ml").mkdir(parents=True, exist_ok=True)
    Path("data/gold").mkdir(parents=True, exist_ok=True)

    if y.nunique() < 2 or y.value_counts().min() < 2 * N_SPLITS:
        model = DummyClassifier(strategy="most_frequent")
        report = ["model=DummyClassifier", "reason=Not enough examples of each class"]
    else:
        # The test set is only used once, after the model has been chosen
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, stratify=y, random_state=42
        )
        cv = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=42)
        report = [f"games={len(df)}", f"popular={int(y.sum())}"]

        results = {}
        for name, estimator in candidates().items():
            scores = cross_val_score(estimator, X_train, y_train, cv=cv, scoring="roc_auc")
            results[name] = scores.mean()
            report.append(f"cv_roc_auc_{name}={scores.mean():.3f} +/- {scores.std():.3f}")

        best = max(results, key=results.get)
        model = candidates()[best].fit(X_train, y_train)
        probabilities = model.predict_proba(X_test)[:, 1]
        report += [
            f"selected_model={best}",
            f"test_roc_auc={roc_auc_score(y_test, probabilities):.3f}",
            f"test_balanced_accuracy={balanced_accuracy_score(y_test, model.predict(X_test)):.3f}",
            "baseline_roc_auc=0.500",
            "baseline_balanced_accuracy=0.500",
            "top_features (drop in test ROC AUC when shuffled):",
        ]

        importance = permutation_importance(
            model, X_test, y_test, scoring="roc_auc", n_repeats=20, random_state=42
        )
        ranking = sorted(zip(FEATURES, importance.importances_mean), key=lambda p: -p[1])
        report += [f"  {name}={value:.3f}" for name, value in ranking[:8]]

    model.fit(X, y)
    joblib.dump(model, "code/ml/steam_popularity_model.pkl")

    text = "\n".join(report) + "\n"
    Path("data/gold/model_metrics.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
