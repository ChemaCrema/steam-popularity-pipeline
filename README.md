# Steam game popularity analytics pipeline

## Implemented tasks

* Structured data ingestion (Steam API)
* Unstructured data ingestion (SteamSpy API)
* Automated batch ingestion using Makefile
* ETL pipeline for cleaning, transformation and validation
* Data deduplication and type validation
* Feature engineering (`review_score`, `popularity_score`, `value_score`)
* Medallion architecture (Bronze, Silver, Gold)
* Machine learning model (Random Forest, selected among three algorithms)
* API for data access (FastAPI)
* Dashboard visualization (Streamlit)
* Automated testing with pytest
* Structured logging and error handling

---

## Project overview

This project consist in the implementation of an end-to-end data pipeline that is able to ingests, processes, and analyzes data from Steam games, with the goal of building a reusable pipeline that transforms raw data into useful insights, with the idea that predicts how likely is that a game is popular.

In order to do the pipeline I used a moderna dat engineering approach as it is especified that includes data ingestion, transformation, storage, maching learning and data serving using an API and a dashboard.

---

## Architecture

It follow a **Medallion Architecture**:
Bronze → Silver → Gold

* **Bronze**: Raw data ingested from Steam API and SteamSpy API (JSON format)
* **Silver**: Cleaned and structured data (CSV)
* **Gold**: Aggregated analytics and features for ML and decision making

---

## Data sources

* **Steam API**

  * Genres, categories, release date, languages, platforms, achievements

  * Game ID
  * Name
  * Price
  * Discount

* **SteamSpy API**

  * Positive reviews
  * Negative reviews
  * Owners (estimated)

---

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
  * `popularity_score`
  * `value_score`
  * `is_popular` (target variable)

### 3. Data aggregation

* Generates summary statistics:

  * Average price
  * Discount distribution
  * Number of popular games
  * Average popularity and value scores

### 4. Machine learning

* Task: predict whether a game is popular without looking at its reviews or owners
* Models compared: logistic regression, random forest and gradient boosting
* Features: initial price, free to play, release year and month, number of languages,
  achievements and platforms, genres, and play modes (single player, co-op, PvP, controller, VR)

### 5. Data serving

* **API (FastAPI)**:

  * Retrieve the game data
  * Predict the popularity
  * Retrieve top valuable games

* **Dashboard (Streamlit)**:

  * Visualize the dataset and analytics
  * Display top games based on value score

---

## Machine learning model

The goal is to predict if a game is popular using only information about the game itself.

### Definition of popularity

```
I decide to consider a game popular if its number of positive reviews is in the top 25% of the dataset.
```

I decide to based this definition on real user behavior, due to the fact that I think is more meaningful than price-based heuristics.

---

## Enhanced value definition

In addition to popularity classification, I define a more complete metric:

```
popularity_score = log(positive_reviews + 1) * review_score

value_score = popularity_score * (1 + discount / 100)
```

This allows to identify games that are:

* popular (many players)
* well rated (good reviews)
* economically attractive (discount)

This transforms the project from a simple analysis into a data product capable of recommending games.

---

## Results

Evaluated on 1,000 games, 250 of them labelled as popular.

| Model | ROC AUC (5-fold cross-validation) |
|---|---|
| Logistic regression | 0.675 ± 0.032 |
| **Random forest (selected)** | **0.709 ± 0.058** |
| Gradient boosting | 0.666 ± 0.040 |

Final evaluation of the random forest on the 20% test set:

| Metric | Model | Baseline |
|---|---|---|
| ROC AUC | **0.733** | 0.500 |
| Balanced accuracy | **0.667** | 0.500 |

Most important features (drop in test ROC AUC when shuffled):

| Feature | Drop |
|---|---|
| Number of languages | 0.130 |
| Number of achievements | 0.066 |
| Initial price | 0.021 |

### Interpretation

* The model separates popular from non-popular games clearly better than chance, but it is far from perfect.
* Number of languages and achievements weigh the most. This is a correlation, not a cause: successful games are often translated and updated after release.

### How it was evaluated

The label `is_popular` is computed from the number of positive reviews, so reviews and owners are **not** used as inputs. An earlier version did use them, which leaked the label and produced a misleading accuracy of about 95%.

The best model is chosen with cross-validation on the training set and then evaluated once on the test set. The full output is in `data/gold/model_metrics.txt`.

Caveats: the data covers the most owned games on Steam, so "popular" means popular among already successful games. Older games have also had more time to collect reviews.

---

## Data lineage

Steam API + SteamSpy API
↓
Bronze layer (raw JSON files)
↓
Merged and cleaned in Silver layer
↓
Aggregated and enriched in Gold layer
↓
Used for machine learning model
↓
Served through API and Dashboard

---

## Limitations

* The model predicts current popularity, not future popularity
* Dataset is biased towards already popular games (the 1,000 most owned games in SteamSpy)
* No temporal data is used (no time-series)
* No concurrent player data is included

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

Predict a game from the dataset:

```
GET /predict/620
```

Predict a new game:

```
POST /predict
{"initial_price": 19.99, "release_year": 2026, "n_languages": 8, "genres": ["Action", "Indie"], "categories": ["Single-player"]}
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
* Top games based on value score

---

## Dashboard preview

Screenshots from an earlier version of the project, with a smaller dataset.

### Price distribution
![Price](docs/images/ddca1.png)

### Discount distribution
![Discount](docs/images/ddca2.png)

### Popularity distribution
![Popularity](docs/images/ddca3.png)

### Top games by value score
![Top Value](docs/images/ddca4.png)

---

## Example usage

The pipeline can be executed with:

```bash
make run
```

And then explored using:

* API (`/docs`)
* Dashboard

---

## How to run the project

### 1. Setup environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run full pipeline

The first run takes around 40 minutes because the Steam API limits the number of requests. Downloaded games are cached, so an interrupted run continues where it stopped.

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
popularity_score: float
value_score: float
is_popular: int
initial_price: float
is_free: int
release_year: int
release_month: int
n_languages: int
n_achievements: int
n_platforms: int
cat_*: int (play modes)
genre_*: int (genres)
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

## Performance considerations

To improve performance:

- Data is processed in batches using a modular pipeline
- Feature engineering is vectorized using pandas
- Only relevant columns are selected in each stage
- API responses are limited (top N results)

Future improvements could include:
- Partitioning large datasets
- Caching API responses
- Using distributed processing (e.g., Spark)

---

## Key files

- ETL pipeline: code/etl/
- ML model: code/ml/train_model.py
- Model features: code/ml/features.py
- API: code/api/main.py
- Dashboard: code/dashboard/app.py
- Tests: test/test_pipeline.py

---

## Author

Individual project done by group 38 studentID: 2501102 studentName: Marcos Gómez Morena
