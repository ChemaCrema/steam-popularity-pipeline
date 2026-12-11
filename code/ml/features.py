"""Model inputs. Nothing here may come from reviews, owners or player counts."""

GENRES = [
    "Action", "Adventure", "Casual", "Indie", "Massively Multiplayer", "Racing",
    "RPG", "Simulation", "Sports", "Strategy", "Free To Play", "Early Access",
]

# column name -> Steam category descriptions that switch it on
CATEGORIES = {
    "cat_single_player": ["Single-player"],
    "cat_multiplayer": ["Multi-player"],
    "cat_coop": ["Co-op", "Online Co-op"],
    "cat_pvp": ["PvP", "Online PvP"],
    "cat_controller": ["Full controller support", "Partial Controller Support"],
    "cat_vr": ["VR Support", "VR Supported", "VR Only"],
}


def genre_column(genre):
    return "genre_" + genre.lower().replace(" ", "_")


FEATURES = [
    "initial_price", "is_free", "release_year", "release_month",
    "n_languages", "n_achievements", "n_platforms",
    *CATEGORIES,
    *[genre_column(g) for g in GENRES],
]
