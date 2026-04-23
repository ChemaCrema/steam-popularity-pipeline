import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib

df = pd.read_csv("data/silver/clean_data.csv")

df = df.dropna()

# simple encoding
df["type"] = df["type"].map({"game": 0, "anime": 1})

features = ["type", "episodes", "year"]
features = [f for f in features if f in df.columns]

X = df[features]
y = df["score"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model = RandomForestRegressor()
model.fit(X_train, y_train)

joblib.dump(model, "code/ml/model.pkl")

print("Model trained")