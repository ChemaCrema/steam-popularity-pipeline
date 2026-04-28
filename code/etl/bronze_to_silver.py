import pandas as pd
import json
from pathlib import Path

def load(file):
    with open(file) as f:
        return json.load(f)

steam = pd.DataFrame(load("data/bronze/steam.json"))
steamspy = pd.DataFrame(load("data/bronze/steamspy.json"))

# SteamSpy como fuente principal porque tiene reviews, owners y genre
df = pd.merge(steamspy, steam, on="id", how="left", suffixes=("_steamspy", "_steam"))

df["name"] = df["name_steamspy"].fillna(df["name_steam"])

df["price"] = pd.to_numeric(df.get("price", 0), errors="coerce").fillna(0)
df["discount"] = pd.to_numeric(df.get("discount", 0), errors="coerce").fillna(0)
df["positive"] = pd.to_numeric(df["positive"], errors="coerce").fillna(0)
df["negative"] = pd.to_numeric(df["negative"], errors="coerce").fillna(0)

df["review_score"] = df["positive"] / (df["positive"] + df["negative"] + 1)

threshold = df["positive"].quantile(0.75)
df["is_popular"] = (df["positive"] >= threshold).astype(int)

df = df[[
    "id", "name", "price", "discount",
    "positive", "negative", "owners", "genre",
    "review_score", "is_popular"
]]

df.drop_duplicates(subset=["id"], inplace=True)

Path("data/silver").mkdir(parents=True, exist_ok=True)
df.to_csv("data/silver/steam_clean.csv", index=False)

print("Silver dataset created (SteamSpy + Steam)")
