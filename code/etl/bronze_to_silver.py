import pandas as pd
import json
from pathlib import Path

def load(file):
    with open(file) as f:
        return json.load(f)

steam = pd.DataFrame(load("data/bronze/steam.json"))

steam.drop_duplicates(subset=["id"], inplace=True)
steam["price"] = pd.to_numeric(steam["price"], errors="coerce").fillna(0)
steam["discount"] = pd.to_numeric(steam["discount"], errors="coerce").fillna(0)

# Variable objetivo simple: popular si está muy rebajado o es gratis/barato
steam["is_popular"] = ((steam["discount"] >= 50) | (steam["price"] <= 5)).astype(int)

Path("data/silver").mkdir(parents=True, exist_ok=True)
steam.to_csv("data/silver/steam_clean.csv", index=False)

print("Steam silver dataset created")
