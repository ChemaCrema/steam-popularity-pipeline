import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
from pathlib import Path

df = pd.read_csv("data/silver/steam_clean.csv")

features = ["price", "discount", "positive", "negative"]
X = df[features]
y = df["is_popular"]

Path("code/ml").mkdir(parents=True, exist_ok=True)
Path("data/gold").mkdir(parents=True, exist_ok=True)

if len(df) < 5 or y.nunique() < 2:
    model = DummyClassifier(strategy="most_frequent")
    model.fit(X, y)
    joblib.dump(model, "code/ml/steam_popularity_model.pkl")

    with open("data/gold/model_metrics.txt", "w") as f:
        f.write("model=DummyClassifier\n")
        f.write("reason=Not enough class variety\n")

    print("Fallback model created.")
else:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    accuracy = accuracy_score(y_test, preds)

    joblib.dump(model, "code/ml/steam_popularity_model.pkl")

    with open("data/gold/model_metrics.txt", "w") as f:
        f.write("model=RandomForestClassifier\n")
        f.write(f"accuracy={accuracy}\n")

    print(f"Steam popularity model trained. Accuracy: {accuracy}")
