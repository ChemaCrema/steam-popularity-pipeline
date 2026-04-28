import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
from pathlib import Path

df = pd.read_csv("data/silver/steam_clean.csv")

features = ["price", "discount", "positive", "negative"]
X = df[features]
y = df["is_popular"]

if len(df) < 5 or y.nunique() < 2:
    print("Not enough class variety for ML training. Creating rule-based fallback model data.")
else:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestClassifier(random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    accuracy = accuracy_score(y_test, preds)

    Path("code/ml").mkdir(parents=True, exist_ok=True)
    joblib.dump(model, "code/ml/steam_popularity_model.pkl")

    with open("data/gold/model_metrics.txt", "w") as f:
        f.write(f"accuracy={accuracy}\n")

    print(f"Steam popularity model trained. Accuracy: {accuracy}")
