from fastapi import FastAPI
import pandas as pd
import joblib

app = FastAPI(title="Steam Game Popularity API")

df = pd.read_csv("data/silver/steam_clean.csv")
model = joblib.load("code/ml/steam_popularity_model.pkl")


@app.get("/")
def root():
    return {"message": "Steam Game Popularity Analytics API"}


@app.get("/games")
def games():
    return df.to_dict(orient="records")


@app.get("/top-discounts")
def top_discounts(limit: int = 10):
    return (
        df.sort_values("discount", ascending=False)
        .head(limit)
        .to_dict(orient="records")
    )
    
@app.get("/top-value-games")
def top_value_games(limit: int = 10):
    return df.sort_values("value_score", ascending=False).head(limit).to_dict(orient="records")

@app.get("/predict")
def predict(price: float, discount: float, positive: int, negative: int):
    features = [[price, discount, positive, negative]]
    pred = model.predict(features)[0]
    prob = model.predict_proba(features)[0][1]

    return {
        "prediction": "popular" if pred == 1 else "not_popular",
        "popular_probability": float(prob)
    }
