import logging
import os

from dotenv import load_dotenv

from massive_lakehouse.client import MassiveClient
from massive_lakehouse.ingestion import TickerIngestionJob
from massive_lakehouse.paginator import CursorPaginator
from massive_lakehouse.sinks import UnityCatalogVolumeSink

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
load_dotenv()

client = MassiveClient(os.environ["MASSIVE_API_KEY"])
job = TickerIngestionJob(
    CursorPaginator(client, max_pages=2),
    UnityCatalogVolumeSink("/Volumes/workspace/stocks/raw/massive"),
    page_limit=100,
)
print(job.run())