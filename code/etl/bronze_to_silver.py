import pandas as pd
import json

def load(file):
    with open(file) as f:
        return json.load(f)

steam = pd.DataFrame(load("data/bronze/steam.json"))
steamspy = pd.DataFrame(load("data/bronze/steamspy.json"))

# merge por id
df = pd.merge(steam, steamspy, on="id", how="inner")

df.drop_duplicates(subset=["id"], inplace=True)

# limpiar
df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)
df["discount"] = pd.to_numeric(df["discount"], errors="coerce").fillna(0)
df["positive"] = pd.to_numeric(df["positive"], errors="coerce").fillna(0)
df["negative"] = pd.to_numeric(df["negative"], errors="coerce").fillna(0)

# score real
df["review_score"] = df["positive"] / (df["positive"] + df["negative"] + 1)

# target: popular = top 25% en reviews positivas
threshold = df["positive"].quantile(0.75)
df["is_popular"] = (df["positive"] >= threshold).astype(int)

df.to_csv("data/silver/steam_clean.csv", index=False)

print("Silver dataset created (Steam + SteamSpy)")
