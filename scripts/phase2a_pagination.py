import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["MASSIVE_API_KEY"]

BASE_URL = "https://api.massive.com/v3/reference/tickers"
MAX_PAGES = 3
PAUSE_SECONDS = 13  # free tier allows 5 requests/min, so wait ~12s+ between calls

url = BASE_URL
params = {"market": "stocks", "active": "true", "limit": 100, "apiKey": API_KEY}

for page_number in range(1, MAX_PAGES + 1):
    response = requests.get(url, params=params, timeout=30)
    print(f"Page {page_number}: HTTP {response.status_code}")
    response.raise_for_status()

    data = response.json()
    results = data.get("results", [])
    if results:
        print(f"  {len(results)} tickers, from {results[0]['ticker']} to {results[-1]['ticker']}")

    next_url = data.get("next_url")
    if not next_url:
        print("No more pages")
        break

    url = next_url
    params = {"apiKey": API_KEY}  # next_url already holds the filters and cursor, but not the key
    time.sleep(PAUSE_SECONDS)