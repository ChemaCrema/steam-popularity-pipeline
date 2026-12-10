import json
from pathlib import Path

import numpy as np
import pandas as pd

from code.ml.features import CATEGORIES, FEATURES, GENRES, genre_column

BRONZE_DIR = Path("data/bronze")
SILVER_DIR = Path("data/silver")


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_silver(steamspy, steam):
    df = pd.merge(
        steamspy, steam, on="id", how="inner", suffixes=("_steamspy", "_steam")
    )
    # Keep games only (no DLC, tools or videos) and remove duplicates
    df = df[df["type"] == "game"].drop_duplicates(subset=["id"]).copy()
    df["name"] = df["name_steam"].fillna(df["name_steamspy"])

    for col in ["price", "initial_price", "discount", "positive", "negative",
                "n_languages", "n_achievements", "n_platforms"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["has_price_data"] = (df["currency"] != "unknown").astype(int)
    df["is_free"] = df["is_free"].astype(int)

    released = pd.to_datetime(df["release_date"], errors="coerce", format="mixed")
    df["release_year"] = released.dt.year
    df["release_month"] = released.dt.month

    df["genre"] = df["genres"].apply(", ".join)
    for genre in GENRES:
        df[genre_column(genre)] = df["genres"].apply(lambda g, x=genre: int(x in g))
    for column, names in CATEGORIES.items():
        df[column] = df["categories"].apply(
            lambda c, n=names: int(any(name in c for name in n))
        )

    # Scores used by the dashboard and the API (not by the model)
    df["review_score"] = df["positive"] / (df["positive"] + df["negative"] + 1)
    df["popularity_score"] = np.log1p(df["positive"]) * df["review_score"]
    df["value_score"] = df["popularity_score"] * (1 + df["discount"] / 100)

    # Target: top 25% by number of positive reviews
    df["is_popular"] = (df["positive"] >= df["positive"].quantile(0.75)).astype(int)

    columns = [
        "id", "name", "price", "discount", "currency", "has_price_data",
        "positive", "negative", "owners", "genre", "review_score",
        "popularity_score", "value_score", "is_popular", *FEATURES,
    ]
    return df[list(dict.fromkeys(columns))]


def main():
    steamspy_path = BRONZE_DIR / "steamspy.json"
    steam_path = BRONZE_DIR / "steam.json"

    if not steamspy_path.exists():
        raise FileNotFoundError("Missing data/bronze/steamspy.json. Run SteamSpy ingestion first.")

    if not steam_path.exists():
        raise FileNotFoundError("Missing data/bronze/steam.json. Run Steam ingestion second.")

    df = build_silver(
        pd.DataFrame(load_json(steamspy_path)), pd.DataFrame(load_json(steam_path))
    )

    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(SILVER_DIR / "steam_clean.csv", index=False)

    print(f"Silver dataset created: {len(df)} games")


if __name__ == "__main__":
    main()
