.PHONY: setup run test validate performance reports clean

PYTHON := python
VENV := .venv
PIP := $(VENV)/Scripts/pip
PY := $(VENV)/Scripts/python

ifeq ($(OS),Windows_NT)
	PIP := $(VENV)\Scripts\pip
	PY := $(VENV)\Scripts\python
else
	PIP := $(VENV)/bin/pip
	PY := $(VENV)/bin/python
endif

setup:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install -r backend/requirements.txt
	cd frontend && npm install
	$(PY) scripts/generate_dataset.py
	$(PY) scripts/load_database.py
	$(PY) scripts/generate_batch_report.py
	$(PY) scripts/generate_hash_report.py
	$(PY) scripts/generate_trending_report.py
	@echo "Setup complete."

run:
	@echo "Starting backend on http://localhost:8000 ..."
	$(PY) -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir backend &
	@echo "Starting frontend on http://localhost:5173 ..."
	cd frontend && npm run dev

test:
	cd backend && $(PY) -m pytest tests/ -v
	cd frontend && npm test

validate:
	$(PY) scripts/validate_project.py

performance:
	$(PY) scripts/performance_test.py

reports:
	$(PY) scripts/generate_batch_report.py
	$(PY) scripts/generate_hash_report.py
	$(PY) scripts/generate_trending_report.py
	$(PY) scripts/performance_test.py

clean:
	rm -rf $(VENV) data/typeahead.db frontend/node_modules frontend/dist
	rm -rf backend/__pycache__ backend/app/__pycache__ backend/.pytest_cache
