.PHONY: api dashboard test seed
api:
	uvicorn app.main:app --reload
dashboard:
	streamlit run dashboard/app.py
test:
	pytest -q
seed:
	python scripts/seed_database.py
