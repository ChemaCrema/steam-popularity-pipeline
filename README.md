# DDCA2026-Final-Project
Game &amp; Anime Analytics Platform

## Project Overview
End-to-end data pipeline analyzing Steam games and anime data.

## Architecture
Bronze → Silver → Gold medallion architecture.

## Data Sources
- Steam API
- Jikan (MyAnimeList API)

## Pipeline Steps
1. Data ingestion
2. Data cleaning
3. Aggregation
4. Machine Learning model
5. API + Dashboard

## ML Model
Random Forest Regressor predicting rating.

## How to run

```bash
python code/ingestion/steam_ingest.py
python code/ingestion/anime_ingest.py
python code/etl/bronze_to_silver.py
python code/etl/silver_to_gold.py
python code/ml/train_model.py
uvicorn code.api.main:app --reload
streamlit run code/dashboard/app.py
