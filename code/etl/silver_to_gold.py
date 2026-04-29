import pandas as pd
from pathlib import Path

df = pd.read_csv("data/silver/steam_clean.csv")

gold = pd.DataFrame({
    "total_games": [len(df)],
    "games_with_price_data": [df["has_price_data"].sum()],
    "avg_price": [df[df["has_price_data"] == 1]["price"].mean()],
    "avg_discount": [df["discount"].mean()],
    "avg_review_score": [df["review_score"].mean()],
    "avg_popularity_score": [df["popularity_score"].mean()],
    "avg_value_score": [df["value_score"].mean()],
    "free_or_cheap_games": [((df["has_price_data"] == 1) & (df["price"] <= 5)).sum()],
    "high_discount_games": [(df["discount"] >= 50).sum()],
    "popular_games": [df["is_popular"].sum()]
})

top_value = df.sort_values("value_score", ascending=False).head(10)

Path("data/gold").mkdir(parents=True, exist_ok=True)

gold.to_csv("data/gold/steam_analytics.csv", index=False)
top_value.to_csv("data/gold/top_value_games.csv", index=False)

print("Steam gold dataset created")
