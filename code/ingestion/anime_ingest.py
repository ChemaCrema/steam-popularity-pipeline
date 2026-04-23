from pathlib import Path
import requests
import json
from datetime import datetime
from code.utils.logger import get_logger

logger = get_logger()

URL = "https://api.jikan.moe/v4/top/anime"

def fetch_anime():
    logger.info("Fetching anime data...")

    res = requests.get(URL)
    data = res.json()

    anime_list = []

    for a in data["data"]:
        anime_list.append({
            "title": a.get("title"),
            "score": a.get("score"),
            "episodes": a.get("episodes"),
            "year": a.get("year"),
            "type": a.get("type"),
            "timestamp": str(datetime.now())
        })

    Path("data/bronze").mkdir(parents=True, exist_ok=True)

    with open("data/bronze/anime.json", "w") as f:
        json.dump(anime_list, f, indent=2)

    logger.info("Anime data saved (bronze).")

if __name__ == "__main__":
    fetch_anime()