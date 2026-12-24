from massive_lakehouse.sinks import UnityCatalogVolumeSink


class FakeFiles:
    def __init__(self):
        self.uploaded = {}

    def upload(self, path, contents, overwrite=False):
        self.uploaded[path] = contents.read().decode("utf-8")


class FakeWorkspaceClient:
    def __init__(self):
        self.files = FakeFiles()


def test_volume_sink_uploads_to_full_path():
    fake = FakeWorkspaceClient()
    sink = UnityCatalogVolumeSink("/Volumes/workspace/stocks/raw/massive/", fake)
    sink.write_text("tickers/page_00001.json", '{"ok": 1}')
    assert fake.files.uploaded == {
        "/Volumes/workspace/stocks/raw/massive/tickers/page_00001.json": '{"ok": 1}'
    }