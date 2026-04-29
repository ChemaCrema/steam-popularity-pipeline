.PHONY: ingest etl ml run api dashboard clean

ingest:
	python3 -m code.ingestion.steamspy_ingest
	python3 -m code.ingestion.steam_ingest

etl:
	python3 -m code.etl.bronze_to_silver
	python3 -m code.etl.silver_to_gold

ml:
	python3 -m code.ml.train_model

run: ingest etl ml

api:
	uvicorn code.api.main:app --reload

dashboard:
	streamlit run code/dashboard/app.py

clean:
	rm -rf data/bronze/*.json data/silver/*.csv data/gold/*.csv code/ml/*.pkl
