# Override on systems where the interpreter is named differently: make data PYTHON=python
PYTHON ?= python3

.PHONY: setup data etl dashboard preview test

setup:
	$(PYTHON) -m pip install -r requirements.txt

data:
	$(PYTHON) data/generate_synthetic.py

etl:
	$(PYTHON) etl/pipeline.py

dashboard:
	$(PYTHON) -m streamlit run dashboard/app.py

preview:
	$(PYTHON) docs/make_preview.py

test:
	$(PYTHON) -m pytest -q
