import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["MASSIVE_API_KEY"]

BASE_URL = "https://api.massive.com/v3/reference/tickers"
MAX_PAGES = 3
MAX_RETRIES = 3
BACKOFF_SECONDS = 5
PAUSE_SECONDS = 13
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def get_with_retries(url, params):
    """GET a URL, retrying temporary failures with a doubling wait."""
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = requests.get(url, params=params, timeout=30)
        except (requests.ConnectionError, requests.Timeout) as exc:
            reason = type(exc).__name__
        else:
            if response.status_code == 200:
                return response
            if response.status_code not in RETRYABLE_STATUS:
                # e.g. 401 bad key, 404 wrong path: retrying cannot help
                raise RuntimeError(f"HTTP {response.status_code}: not retryable")
            reason = f"HTTP {response.status_code}"

        if attempt == MAX_RETRIES:
            raise RuntimeError(f"Gave up after {MAX_RETRIES} retries ({reason})")
        wait = BACKOFF_SECONDS * 2**attempt
        print(f"  {reason}; retry {attempt + 1}/{MAX_RETRIES} in {wait}s")
        time.sleep(wait)


url = BASE_URL
params = {"market": "stocks", "active": "true", "limit": 100, "apiKey": API_KEY}

for page_number in range(1, MAX_PAGES + 1):
    data = get_with_retries(url, params).json()
    results = data.get("results", [])
    print(f"Page {page_number}: {len(results)} tickers")

    next_url = data.get("next_url")
    if not next_url:
        print("No more pages")
        break

    url = next_url
    params = {"apiKey": API_KEY}
    time.sleep(PAUSE_SECONDS)