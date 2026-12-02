
import requests

from f1replay.config import OPENF1_BASE_URL, REQUEST_TIMEOUT_SECONDS


def fetch(endpoint: str, **params) -> list[dict]:
    response = requests.get(f"{OPENF1_BASE_URL}/{endpoint}", params=params, timeout = REQUEST_TIMEOUT_SECONDS)
    return response.json()  
    