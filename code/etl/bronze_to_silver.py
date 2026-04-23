import pandas as pd
import json

def load(file):
    with open(file) as f:
        return json.load(f)

steam = pd.DataFrame(load("data/bronze/steam.json"))
anime = pd.DataFrame(load("data/bronze/anime.json"))

steam["type"] = "game"
anime["type"] = "anime"

anime.rename(columns={"title": "name"}, inplace=True)

df = pd.concat([steam, anime], ignore_index=True)

df.drop_duplicates(inplace=True)
df.fillna(0, inplace=True)

df.to_csv("data/silver/clean_data.csv", index=False)

print("Silver dataset created")