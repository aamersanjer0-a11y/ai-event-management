# Windows PowerShell: .\scripts\setup.ps1
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python scripts\check_env.py
python -m pytest -q
Write-Host "Hazir. Aktif etmek icin: .\.venv\Scripts\Activate.ps1"
