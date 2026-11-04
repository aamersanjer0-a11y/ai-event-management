.PHONY: setup check test lint evaluate dashboard
setup:
	python -m venv .venv && . .venv/bin/activate && pip install -U pip && pip install -e ".[dev]"
test:
	pytest
lint:
	ruff check src tests
evaluate:
	python -m eventai.cli evaluate
dashboard:
	streamlit run src/eventai/dashboard/app.py
check:
	python scripts/check_env.py
