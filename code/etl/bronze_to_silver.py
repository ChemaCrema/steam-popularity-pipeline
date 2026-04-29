import json
from pathlib import Path

import numpy as np
import pandas as pd


BRONZE_DIR = Path("data/bronze")
SILVER_DIR = Path("data/silver")


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    steamspy_path = BRONZE_DIR / "steamspy.json"
    steam_path = BRONZE_DIR / "steam.json"

    if not steamspy_path.exists():
        raise FileNotFoundError("Missing data/bronze/steamspy.json. Run SteamSpy ingestion first.")

    if not steam_path.exists():
        raise FileNotFoundError("Missing data/bronze/steam.json. Run Steam price ingestion second.")

    steamspy = pd.DataFrame(load_json(steamspy_path))
    steam = pd.DataFrame(load_json(steam_path))

    # Merge SteamSpy engagement data with Steam Store price data
    df = pd.merge(
        steamspy,
        steam,
        on="id",
        how="left",
        suffixes=("_steamspy", "_steam")
    )

    # Unified name column
    if "name_steamspy" in df.columns and "name_steam" in df.columns:
        df["name"] = df["name_steamspy"].fillna(df["name_steam"])
    elif "name_steamspy" in df.columns:
        df["name"] = df["name_steamspy"]
    elif "name_steam" in df.columns:
        df["name"] = df["name_steam"]
    else:
        df["name"] = "unknown"

    # Numeric validation and cleaning
    df["price"] = pd.to_numeric(df.get("price"), errors="coerce").fillna(0)
    df["initial_price"] = pd.to_numeric(df.get("initial_price"), errors="coerce").fillna(0)
    df["discount"] = pd.to_numeric(df.get("discount"), errors="coerce").fillna(0)

    df["positive"] = pd.to_numeric(df.get("positive"), errors="coerce").fillna(0)
    df["negative"] = pd.to_numeric(df.get("negative"), errors="coerce").fillna(0)

    # Basic metadata / data quality flags
    df["has_price_data"] = df["currency"].notna().astype(int) if "currency" in df.columns else 0
    df["currency"] = df.get("currency", "unknown").fillna("unknown")

    # Review quality score
    df["review_score"] = df["positive"] / (df["positive"] + df["negative"] + 1)

    # Composite popularity and value scores
    # popularity_score combines scale of attention and review quality
    df["popularity_score"] = np.log1p(df["positive"]) * df["review_score"]

    # value_score boosts popular/high-quality games that currently have discounts
    df["value_score"] = df["popularity_score"] * (1 + df["discount"] / 100)

    # Binary target for ML: top 25% by positive review count
    threshold = df["positive"].quantile(0.75)
    df["is_popular"] = (df["positive"] >= threshold).astype(int)

    # Deduplication
    df.drop_duplicates(subset=["id"], inplace=True)

    # Final clean schema
    final_columns = [
        "id",
        "name",
        "price",
        "initial_price",
        "discount",
        "currency",
        "has_price_data",
        "positive",
        "negative",
        "owners",
        "genre",
        "review_score",
        "popularity_score",
        "value_score",
        "is_popular",
    ]

    for col in final_columns:
        if col not in df.columns:
            df[col] = None

    df = df[final_columns]

    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(SILVER_DIR / "steam_clean.csv", index=False)

    print("Silver dataset created (SteamSpy + Steam AppDetails)")


if __name__ == "__main__":
    main()
