from pathlib import Path
import requests
import json
from datetime import datetime
from code.utils.logger import get_logger

logger = get_logger()

STEAMSPY_PATH = Path("data/bronze/steamspy.json")
OUTPUT_PATH = Path("data/bronze/steam.json")

def fetch_steam_prices():
    logger.info("Fetching Steam price data from appdetails...")

    if not STEAMSPY_PATH.exists():
        raise FileNotFoundError("Run steamspy_ingest first. steamspy.json not found.")

    with open(STEAMSPY_PATH) as f:
        steamspy_games = json.load(f)

    output = []

    for game in steamspy_games:
        app_id = game["id"]
        url = f"https://store.steampowered.com/api/appdetails?appids={app_id}&filters=price_overview,basic"

        try:
            res = requests.get(url, timeout=10)
            data = res.json()
            app_data = data.get(str(app_id), {})

            if not app_data.get("success"):
                continue

            info = app_data.get("data", {})
            price_info = info.get("price_overview", {})

            output.append({
                "id": app_id,
                "name": game.get("name"),
                "price": price_info.get("final", 0) / 100 if price_info else 0,
                "initial_price": price_info.get("initial", 0) / 100 if price_info else 0,
                "discount": price_info.get("discount_percent", 0) if price_info else 0,
                "currency": price_info.get("currency", "unknown") if price_info else "unknown",
                "timestamp": str(datetime.now())
            })

        except Exception as e:
            logger.error(f"Error fetching Steam app {app_id}: {e}")

    Path("data/bronze").mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)

    logger.info("Steam appdetails price data saved.")

if __name__ == "__main__":
    fetch_steam_prices()
