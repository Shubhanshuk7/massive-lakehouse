import io
from pathlib import Path


class LocalFileSink:
    """Writes files under a root folder on this machine."""

    def __init__(self, root):
        self._root = Path(root)

    def write_text(self, relative_path, content):
        target = self._root / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return str(target)


class UnityCatalogVolumeSink:
    """Uploads files to a Unity Catalog volume using the Databricks Files API."""

    def __init__(self, volume_root, workspace_client=None):
        self._root = volume_root.rstrip("/")
        self._client = workspace_client

    def write_text(self, relative_path, content):
        if self._client is None:
            from databricks.sdk import WorkspaceClient  # imported only when needed

            self._client = WorkspaceClient()
        full_path = f"{self._root}/{relative_path}"
        self._client.files.upload(full_path, io.BytesIO(content.encode("utf-8")), overwrite=True)
        return full_path