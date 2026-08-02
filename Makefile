.PHONY: all
all:
	python src/simulate_data.py
	python src/analyze.py
	python src/dashboard.py
	pytest tests/ -v
