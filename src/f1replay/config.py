from pathlib import Path

# Raíz del proyecto (dos niveles por encima de este fichero: src/f1replay/config.py)
BASE_DIR = Path(__file__).resolve().parents[2]

# Rutas de datos
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# API
OPENF1_BASE_URL = "https://api.openf1.org/v1"
REQUEST_PAUSE_SECONDS = 0.5      # pausa entre peticiones
REQUEST_TIMEOUT_SECONDS = 30

# Endpoints que se descargan por sesión
ENDPOINTS = [
    "drivers",
    "laps",
    "position",
    "intervals",
    "stints",
    "pit",
    "race_control",
    "weather",
]