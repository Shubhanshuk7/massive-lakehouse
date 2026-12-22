import logging
import os

from dotenv import load_dotenv

from massive_lakehouse.client import MassiveClient
from massive_lakehouse.paginator import CursorPaginator

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
load_dotenv()

client = MassiveClient(os.environ["MASSIVE_API_KEY"])
paginator = CursorPaginator(client, max_pages=3)

params = {"market": "stocks", "active": "true", "limit": 100}
for number, data in paginator.pages("/v3/reference/tickers", params):
    print(f"Page {number}: {len(data.get('results', []))} tickers")