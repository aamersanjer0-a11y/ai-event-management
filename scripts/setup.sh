#!/usr/bin/env bash
# Linux / macOS: bash scripts/setup.sh
set -e
python3 -m venv .venv
. .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
[ -f .env ] || cp .env.example .env
python scripts/check_env.py
python -m pytest -q
echo "Hazir. Aktif etmek icin: source .venv/bin/activate"
