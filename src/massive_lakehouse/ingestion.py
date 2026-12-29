import json
from datetime import datetime, timezone


class TickerIngestionJob:
    """Lands one snapshot of stock tickers as raw JSON pages plus a manifest.

    snapshot_date=None means "latest". Pass a date to fetch the list as of that day.
    """

    ENDPOINT = "/v3/reference/tickers"

    def __init__(self, paginator, sink, page_limit=1000, market="stocks", snapshot_date=None):
        self._paginator = paginator
        self._sink = sink
        self._page_limit = page_limit
        self._market = market
        self._snapshot_date = snapshot_date

    def run(self):
        started = datetime.now(timezone.utc)
        run_id = started.strftime("%Y%m%dT%H%M%SZ")
        partition_date = (self._snapshot_date or started.date()).isoformat()
        prefix = f"tickers/snapshot_date={partition_date}/run_id={run_id}"

        params = {"market": self._market, "active": "true", "limit": self._page_limit}
        if self._snapshot_date:
            params["date"] = self._snapshot_date.isoformat()

        pages = records = 0
        for number, data in self._paginator.pages(self.ENDPOINT, params):
            self._sink.write_text(f"{prefix}/page_{number:05d}.json", json.dumps(data))
            pages += 1
            records += len(data.get("results", []))

        manifest = {
            "run_id": run_id,
            "snapshot_date": partition_date,
            "pages": pages,
            "records": records,
            "params": params,
            "started_at": started.isoformat(),
            "finished_at": datetime.now(timezone.utc).isoformat(),
        }
        # Written last: a run with no manifest was interrupted and should be ignored
        self._sink.write_text(f"{prefix}/_manifest.json", json.dumps(manifest, indent=2))
        return manifest