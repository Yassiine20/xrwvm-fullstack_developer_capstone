import os
from urllib.parse import quote

import requests

backend_url = os.getenv("backend_url", "http://127.0.0.1:3030").rstrip("/")
sentiment_analyzer_url = os.getenv(
    "sentiment_analyzer_url", "http://127.0.0.1:5050"
).rstrip("/")


def _request(method, url, **kwargs):
    response = requests.request(method, url, timeout=(5, 15), **kwargs)
    response.raise_for_status()
    return response.json()


def get_request(endpoint, value=None):
    suffix = "" if value is None else "/" + quote(str(value), safe="")
    return _request("GET", f"{backend_url}/{endpoint}{suffix}")


def analyze_review_sentiments(text):
    result = _request("POST", f"{sentiment_analyzer_url}/analyze", json={"text": text})
    if result.get("sentiment") not in ("negative", "neutral", "positive"):
        raise requests.RequestException("Invalid analyzer response")
    return result["sentiment"]


def post_review(data_dict):
    return _request("POST", f"{backend_url}/insert_review", json=data_dict)
