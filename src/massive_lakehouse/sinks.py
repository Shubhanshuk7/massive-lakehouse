from pathlib import Path


class LocalFileSink:
    """Writes files under a root folder. Later we add a sink for Databricks volumes."""

    def __init__(self, root):
        self._root = Path(root)

    def write_text(self, relative_path, content):
        target = self._root / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return str(target)