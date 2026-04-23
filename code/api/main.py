from fastapi import FastAPI
import pandas as pd
import joblib

app = FastAPI()

df = pd.read_csv("data/silver/clean_data.csv")
model = joblib.load("code/ml/model.pkl")

@app.get("/games")
def games():
    return df[df["type"] == "game"].to_dict(orient="records")

@app.get("/anime")
def anime():
    return df[df["type"] == "anime"].to_dict(orient="records")

@app.get("/predict")
def predict(type: int, year: int, episodes: int):
    pred = model.predict([[type, year, episodes]])
    return {"predicted_score": float(pred[0])}