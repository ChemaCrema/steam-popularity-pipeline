import importlib.util
from pathlib import Path

import pandas as pd

# Loaded by path: the "code" folder has the same name as a standard library module
spec = importlib.util.spec_from_file_location("features", Path("code/ml/features.py"))
features = importlib.util.module_from_spec(spec)
spec.loader.exec_module(features)


def test_model_inputs_do_not_leak_the_label():
    forbidden = {"positive", "negative", "owners", "review_score",
                 "popularity_score", "value_score", "is_popular"}
    assert forbidden.isdisjoint(features.FEATURES)


def test_silver_has_every_model_input():
    df = pd.read_csv("data/silver/steam_clean.csv")
    assert set(features.FEATURES).issubset(df.columns)
