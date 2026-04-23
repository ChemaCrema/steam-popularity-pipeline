from pathlib import Path
import requests
import json
from datetime import datetime
from code.utils.logger import get_logger

logger = get_logger()

STEAM_URL = "https://store.steampowered.com/api/featuredcategories"

def fetch_steam_games():
    logger.info("Fetching Steam data...")
    response = requests.get(STEAM_URL)
    data = response.json()

    games = data.get("specials", {}).get("items", [])

    output = []
    for g in games:
        output.append({
            "id": g.get("id"),
            "name": g.get("name"),
            "price": g.get("final_price", 0) / 100,
            "discount": g.get("discount_percent", 0),
            "timestamp": str(datetime.now())
        })

    BASE_DIR = Path(__file__).resolve().parents[2]
    output_path = BASE_DIR / "data" / "bronze" / "steam.json"

    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)

    logger.info("Steam data saved (bronze).")

if __name__ == "__main__":
    fetch_steam_games()