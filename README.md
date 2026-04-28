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

* **Steam API**

  * Game ID
  * Name
  * Price
  * Discount

* **SteamSpy API**

  * Positive reviews
  * Negative reviews
  * Owners (estimated)
  * Genre

## Pipeline steps

### 1. Data ingestion

* Fetches real-time data from the Steam API
* Fetches popularity-related data from the SteamSpy API
* Stores raw data in `data/bronze/`

### 2. Data processing (ETL)

* Merges Steam and SteamSpy datasets
* Cleans and validates the data
* Removes duplicates
* Standardizes the data types
* Creates features:

  * `review_score`
  * `is_popular` (target variable)

### 3. Data aggregation

* Generates summary statistics:

  * Average price
  * Discount distribution
  * Number of popular games

### 4. Machine learning

* Model: **Random forest classifier**
* Task: Predict if a game is going to be popular
* Features:

  * Price
  * Discount
  * Positive reviews
  * Negative reviews

### 5. Data serving

* **API (FastAPI)**:

  * Retrieve the game data
  * Predict the popularity
* **Dashboard (Streamlit)**:

  * Visualize the dataset and analytics

## Machine learning model

The goal is that the model is able to predict if a game is going to be popular or not using the user engagement.

### Definition of popularity

```
I decide to consider a game popular if its number of positive reviews is in the top 25% of the dataset.
```

 I decide to based this definition on real user behavior, due to the fact that I think is more meaningful than price-based heuristics.

## Results interpretation

From the analysis:

* Most games are **not classified as popular**, which is expected in real-world datasets.
* Popular games show **significantly higher positive review counts**.
* Discount alone does not determine popularity.
* Games with **high engagement (reviews and owners)** are more likely to be classified as popular.
* Free-to-play games dominate the dataset, which explains the low average price.

The model achieved an accuracy of approximately:

```
95%
```

Taking into account this high accuracy we can think that the model captures strong patterns, although it may also indicate dataset imbalance.

---

## API

Run:

```bash
make api
```

Open:

```
http://127.0.0.1:8000/docs
```

Example request:

```
/predict?price=9.99&discount=50&positive=5000&negative=300
```

Example response:

```json
{
  "prediction": "popular",
  "popular_probability": 0.87
}
```

---

## Dashboard

Run:

```bash
make dashboard
```

Open:

```
http://localhost:8501
```

The dashboard includes:

* Dataset overview
* Price distribution
* Discount distribution
* Popularity distribution
* Top discounted games

---

## How to run the project

### 1. Setup environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run full pipeline

```bash
make run
```

### 3. Run API

```bash
make api
```

### 4. Run dashboard

```bash
make dashboard
```

---

## Repository structure

```
code/
├── ingestion/
├── etl/
├── ml/
├── api/
├── dashboard/
├── utils/

data/
├── bronze/
├── silver/
├── gold/

test/
docs/
example/
misc/
```

---

## Testing

```bash
pytest test/
```

---

## Data contract

Silver dataset schema:

```
id: int
name: string
price: float
discount: float
positive: int
negative: int
review_score: float
is_popular: int
```

---

## Logging

The pipeline uses structured logging to track:

* Data ingestion
* Processing steps
* Errors and execution flow

---

## Pipeline flow

```
Steam API + SteamSpy API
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
```

---

## Author

Individual project done by group 38 studentID: 2501102 studentName: Marcos Gómez Morena
