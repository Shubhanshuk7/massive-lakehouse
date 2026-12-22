import os

import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ["MASSIVE_API_KEY"]

response = requests.get(
    "https://api.massive.com/v3/reference/tickers",
    params={"market": "stocks", "active": "true", "limit": 5, "apiKey": api_key},
    timeout=30,
)
print("HTTP status:", response.status_code)

data = response.json()
for item in data.get("results", []):
    print(item["ticker"], "-", item["name"])
print("More pages available:", "next_url" in data)