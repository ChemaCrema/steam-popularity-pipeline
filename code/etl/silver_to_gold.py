import pandas as pd
from pathlib import Path

df = pd.read_csv("data/silver/steam_clean.csv")

gold = pd.DataFrame({
    "total_games": [len(df)],
    "avg_price": [df["price"].mean()],
    "avg_discount": [df["discount"].mean()],
    "free_or_cheap_games": [(df["price"] <= 5).sum()],
    "high_discount_games": [(df["discount"] >= 50).sum()],
    "popular_games": [df["is_popular"].sum()]
})

Path("data/gold").mkdir(parents=True, exist_ok=True)
gold.to_csv("data/gold/steam_analytics.csv", index=False)

print("Steam gold dataset created")
