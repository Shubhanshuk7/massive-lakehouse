import json

from massive_lakehouse.ingestion import TickerIngestionJob
from massive_lakehouse.sinks import LocalFileSink


class FakePaginator:
    def pages(self, path, params):
        yield 1, {"results": [{"ticker": "A"}, {"ticker": "AA"}], "next_url": "https://x"}
        yield 2, {"results": [{"ticker": "AAPL"}]}


def test_lands_pages_and_manifest(tmp_path):
    manifest = TickerIngestionJob(FakePaginator(), LocalFileSink(tmp_path)).run()

    files = sorted(p.name for p in tmp_path.rglob("*.json"))
    assert files == ["_manifest.json", "page_00001.json", "page_00002.json"]
    assert (manifest["pages"], manifest["records"]) == (2, 3)

    saved = json.loads(next(tmp_path.rglob("_manifest.json")).read_text())
    assert saved["records"] == 3