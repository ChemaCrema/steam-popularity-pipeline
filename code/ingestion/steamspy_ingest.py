import json
import os
import time
from datetime import datetime
from pathlib import Path

import requests

from code.utils.logger import get_logger

logger = get_logger()

URL = "https://steamspy.com/api.php"
OUTPUT_PATH = Path("data/bronze/steamspy.json")
# Each page has 1000 games, sorted by owners. SteamSpy allows one "all" request per minute.
PAGES = int(os.getenv("PAGES", "1"))


def fetch_steamspy():
    games = {}

    for page in range(PAGES):
        if page:
            time.sleep(61)
        logger.info(f"Fetching SteamSpy page {page + 1}/{PAGES}...")
        res = requests.get(URL, params={"request": "all", "page": page}, timeout=60)
        res.raise_for_status()

        for game_id, g in res.json().items():
            games[int(game_id)] = {
                "id": int(game_id),
                "name": g.get("name"),
                "positive": g.get("positive", 0),
                "negative": g.get("negative", 0),
                "owners": g.get("owners"),
                "timestamp": str(datetime.now()),
            }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(list(games.values()), indent=2), encoding="utf-8")
    logger.info(f"SteamSpy data saved (bronze): {len(games)} games")


if __name__ == "__main__":
    fetch_steamspy()
