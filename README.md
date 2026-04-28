# Steam game popularity analytics pipeline

## Project overview

This project consist in the implementation of an end-to-end data pipeline that is able to ingests, processes, and analyzes data from Steam games, with the goal of building a reusable pipeline that transforms raw data into useful insights, with the idea that predicts how likely is that a game is popular.

In order to do the pipeline I used a moderna dat engineering approach as it is especified that includes data ingestion, transformation, storage, maching learning and data serving using an API and a dashboard.

## Architecture

It follow a **Medallion Architecture**: 
Bronze → Silver → Gold


- **Bronze**: Raw data ingested from Steam API (JSON format)
- **Silver**: Cleaned and structured data (CSV)
- **Gold**: Aggregated analytics and features for ML

## Data sources

- **Steam API**  
  Used to retrieve game information such as:
  - Game ID
  - Name
  - Price
  - Discount
    
## Pipeline Steps

### 1. Data ingestion
- Fetches real-time data from Steam API
- Stores raw data in `data/bronze/`

### 2. Data processing (ETL)
- Cleans and validates the data
- Removes the duplicates
- Standardizes the types
- Creates new feature:
  - `is_popular` (binary classification target)

### 3. Data aggregation
- It generates summary statistics:
  - Average price
  - Discount distribution
  - Number of popular games

### 4. Machine learning
- Model: **Random Forest Classifier**
- Task: Predict if a game is gonna be popular
- Features:
  - Price
  - Discount

### 5. Data serving
- **API (FastAPI)**:
  - Retrieve games
  - Predict the popularity
- **Dashboard (Streamlit)**:
  - Visualize the dataset and metrics

## Machine Learning Model

The goal is that the model is able to predict if a game is goin to be popular or not.

For this goal I used this definition of popularity:

is_popular = 1 if discount >= 50% OR price <= 5€

This is a simple way to determine how popular a game is based on the market behavior.

## How to run the project

1. Setup environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

2. Run full pipeline
make run

3. Run API
make api
Open: http://127.0.0.1:8000/docs

4. Run dashboard
make dashboard


Pipeline Flow
Steam API
   ↓
Bronze (raw JSON)
   ↓
Silver (clean CSV)
   ↓
Gold (analytics)
   ↓
ML Model
   ↓
API + Dashboard

