import pandas as pd

def test_data_exists():
    df = pd.read_csv("data/silver/clean_data.csv")
    assert len(df) > 0