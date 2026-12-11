import json
import re
import time
from datetime import datetime
from pathlib import Path

import requests

from code.utils.logger import get_logger

logger = get_logger()

STEAMSPY_PATH = Path("data/bronze/steamspy.json")
OUTPUT_PATH = Path("data/bronze/steam.json")
URL = "https://store.steampowered.com/api/appdetails"
DELAY = 1.5      # the Store API allows roughly 200 requests every 5 minutes
RETRY_WAIT = 60
MAX_RETRIES = 6


def count_languages(html):
    # "English<strong>*</strong>, French<br><strong>*</strong>languages with ..."
    text = re.sub(r"<[^>]+>|\*", "", (html or "").split("<br>")[0])
    return len([part for part in text.split(",") if part.strip()])


def parse_app(app_id, info):
    price = info.get("price_overview") or {}
    return {
        "id": app_id,
        "name": info.get("name"),
        "type": info.get("type"),
        "is_free": bool(info.get("is_free")),
        "price": price.get("final", 0) / 100,
        "initial_price": price.get("initial", 0) / 100,
        "discount": price.get("discount_percent", 0),
        "currency": price.get("currency", "unknown"),
        "release_date": (info.get("release_date") or {}).get("date", ""),
        "genres": [g["description"] for g in info.get("genres") or []],
        "categories": [c["description"] for c in info.get("categories") or []],
        "n_platforms": sum(bool(v) for v in (info.get("platforms") or {}).values()),
        "n_languages": count_languages(info.get("supported_languages")),
        "n_achievements": (info.get("achievements") or {}).get("total", 0),
        "timestamp": str(datetime.now()),
    }


def request_app(app_id):
    params = {"appids": app_id, "cc": "us", "l": "english"}

    for _ in range(MAX_RETRIES):
        try:
            res = requests.get(URL, params=params, timeout=20)
            if res.status_code == 200:
                # Some responses start with a UTF-8 BOM
                data = json.loads(res.content.decode("utf-8-sig"))
                if data:
                    return data.get(str(app_id), {})
            logger.info(f"Steam is limiting requests, waiting {RETRY_WAIT}s...")
        except (requests.RequestException, ValueError) as e:
            logger.error(f"Error fetching Steam app {app_id}: {e}")
        time.sleep(RETRY_WAIT)

    return None


def load_cache():
    if not OUTPUT_PATH.exists():
        return {}
    rows = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
    # Rows from the previous version have no "type" and are downloaded again
    return {row["id"]: row for row in rows if "type" in row}


def save(rows):
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(list(rows.values()), indent=2), encoding="utf-8")


def fetch_steam_details():
    if not STEAMSPY_PATH.exists():
        raise FileNotFoundError("Run steamspy_ingest first. steamspy.json not found.")

    games = json.loads(STEAMSPY_PATH.read_text(encoding="utf-8"))
    rows = load_cache()
    pending = [g["id"] for g in games if g["id"] not in rows]
    logger.info(f"Fetching Steam details for {len(pending)} games ({len(rows)} cached)...")

    for i, app_id in enumerate(pending, 1):
        result = request_app(app_id)
        if result and result.get("success"):
            rows[app_id] = parse_app(app_id, result.get("data", {}))

        if i % 25 == 0:
            save(rows)
            logger.info(f"{i}/{len(pending)} games processed")
        time.sleep(DELAY)

    save(rows)
    logger.info(f"Steam details saved: {len(rows)} games")


if __name__ == "__main__":
    fetch_steam_details()
