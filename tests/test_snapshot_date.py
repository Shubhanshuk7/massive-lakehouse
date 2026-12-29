from datetime import date

from massive_lakehouse.ingestion import TickerIngestionJob
from massive_lakehouse.sinks import LocalFileSink


class RecordingPaginator:
    def __init__(self):
        self.params = None

    def pages(self, path, params):
        self.params = params
        yield 1, {"results": [{"ticker": "A"}]}


def test_snapshot_date_is_sent_and_used_in_path(tmp_path):
    paginator = RecordingPaginator()
    TickerIngestionJob(paginator, LocalFileSink(tmp_path), snapshot_date=date(2025, 12, 26)).run()
    assert paginator.params["date"] == "2025-12-26"
    assert (tmp_path / "tickers" / "snapshot_date=2025-12-26").exists()


def test_latest_snapshot_sends_no_date(tmp_path):
    paginator = RecordingPaginator()
    TickerIngestionJob(paginator, LocalFileSink(tmp_path)).run()
    assert "date" not in paginator.params