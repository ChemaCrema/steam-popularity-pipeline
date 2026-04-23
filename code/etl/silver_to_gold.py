import pandas as pd

df = pd.read_csv("data/silver/clean_data.csv")

# basic analytics dataset
gold = df.groupby("type").agg({
    "score": "mean",
    "price": "mean" if "price" in df.columns else "count"
}).reset_index()

gold.to_csv("data/gold/analytics.csv", index=False)

print("Gold dataset created")