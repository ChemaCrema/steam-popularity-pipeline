import pandas as pd
from pathlib import Path


def test_steam_clean_file_exists():
    path = Path("data/silver/steam_clean.csv")
    assert path.exists()


def test_steam_clean_has_rows():
    df = pd.read_csv("data/silver/steam_clean.csv")
    assert len(df) > 0


def test_required_columns_exist():
    df = pd.read_csv("data/silver/steam_clean.csv")

    required_columns = {
        "id",
        "price",
        "discount",
        "positive",
        "negative",
        "review_score",
        "is_popular",
    }

    assert required_columns.issubset(set(df.columns))


def test_popularity_column_is_binary():
    df = pd.read_csv("data/silver/steam_clean.csv")
    assert set(df["is_popular"].unique()).issubset({0, 1})
