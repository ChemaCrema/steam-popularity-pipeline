import requests
import json
from pathlib import Path
from datetime import datetime
from code.utils.logger import get_logger

logger = get_logger()

URL = "https://steamspy.com/api.php?request=top100in2weeks"

def fetch_steamspy():
    logger.info("Fetching SteamSpy data...")

    res = requests.get(URL)
    data = res.json()

    games = []

    for game_id, g in data.items():
        games.append({
            "id": int(game_id),
            "name": g.get("name"),
            "positive": g.get("positive", 0),
            "negative": g.get("negative", 0),
            "owners": g.get("owners"),
            "genre": g.get("genre"),
            "timestamp": str(datetime.now())
        })

    Path("data/bronze").mkdir(parents=True, exist_ok=True)

    with open("data/bronze/steamspy.json", "w") as f:
        json.dump(games, f, indent=2)

    logger.info("SteamSpy data saved (bronze)")

if __name__ == "__main__":
    fetch_steamspy()
