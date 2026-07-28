.PHONY: setup data etl dashboard test

setup:
	pip install -r requirements.txt

data:
	python data/generate_synthetic.py

etl:
	python etl/pipeline.py

dashboard:
	streamlit run dashboard/app.py

test:
	pytest -q
