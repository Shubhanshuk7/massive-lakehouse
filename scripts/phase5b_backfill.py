import argparse
import logging
import os
from datetime import date

from dotenv import load_dotenv

from massive_lakehouse.client import MassiveClient
from massive_lakehouse.ingestion import TickerIngestionJob
from massive_lakehouse.paginator import CursorPaginator
from massive_lakehouse.sinks import UnityCatalogVolumeSink

parser = argparse.ArgumentParser(description="Land one ticker snapshot in the UC volume")
parser.add_argument("--date", type=date.fromisoformat, help="YYYY-MM-DD; leave out for latest")
parser.add_argument("--max-pages", type=int, default=2)
args = parser.parse_args()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
load_dotenv()

client = MassiveClient(os.environ["MASSIVE_API_KEY"])
job = TickerIngestionJob(
    CursorPaginator(client, max_pages=args.max_pages),
    UnityCatalogVolumeSink("/Volumes/workspace/stocks/raw/massive"),
    page_limit=100,
    snapshot_date=args.date,
)
print(job.run())