from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import joblib

from code.ml.features import CATEGORIES, FEATURES, GENRES, genre_column

app = FastAPI(title="Steam Game Popularity API")

df = pd.read_csv("data/silver/steam_clean.csv")
model = joblib.load("code/ml/steam_popularity_model.pkl")


def records(frame):
    # JSON has no NaN, so missing values are returned as null
    return frame.astype(object).where(frame.notna(), None).to_dict(orient="records")


def score(row):
    features = pd.DataFrame([row], columns=FEATURES).astype(float)
    classes = list(model.classes_)
    prob = model.predict_proba(features)[0][classes.index(1)] if 1 in classes else 0.0
    pred = model.predict(features)[0]
    return {
        "prediction": "popular" if pred == 1 else "not_popular",
        "popular_probability": float(prob),
    }


class Game(BaseModel):
    initial_price: float = 0
    release_year: int
    release_month: int = 1
    n_languages: int = 1
    n_achievements: int = 0
    n_platforms: int = 1
    genres: list[str] = []
    categories: list[str] = []


@app.get("/")
def root():
    return {"message": "Steam Game Popularity Analytics API"}


@app.get("/games")
def games():
    return records(df)


@app.get("/top-discounts")
def top_discounts(limit: int = 10):
    return records(df.sort_values("discount", ascending=False).head(limit))


@app.get("/top-value-games")
def top_value_games(limit: int = 10):
    return records(df.sort_values("value_score", ascending=False).head(limit))


@app.get("/predict/{game_id}")
def predict_known_game(game_id: int):
    match = df[df["id"] == game_id]
    if match.empty:
        raise HTTPException(status_code=404, detail="Game not found in the dataset")
    row = match.iloc[0]
    return {
        "name": row["name"],
        "actually_popular": bool(row["is_popular"]),
        **score({f: row[f] for f in FEATURES}),
    }


@app.post("/predict")
def predict(game: Game):
    row = game.model_dump(exclude={"genres", "categories"})
    row["is_free"] = int(game.initial_price == 0)
    for column, names in CATEGORIES.items():
        row[column] = int(any(name in game.categories for name in names))
    for genre in GENRES:
        row[genre_column(genre)] = int(genre in game.genres)
    return score(row)
