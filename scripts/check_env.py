"""Environment check: python scripts/check_env.py"""
import importlib
import sys

REQUIRED = ["pandas", "numpy", "sklearn", "xgboost", "joblib", "requests", "holidays", "streamlit"]
missing = []
print(f"Python {sys.version.split()[0]}")
for name in REQUIRED:
    try:
        m = importlib.import_module(name)
        print(f"  OK       {name:12s} {getattr(m, '__version__', '')}")
    except ImportError:
        print(f"  MISSING  {name}")
        missing.append(name)
if missing:
    print("\nMissing packages -> pip install -e \".[dev]\"")
    sys.exit(1)
print("\nEnvironment ready.")
