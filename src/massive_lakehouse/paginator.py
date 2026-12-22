class CursorPaginator:
    """Follows next_url from page to page, optionally stopping after max_pages."""

    def __init__(self, client, max_pages=None):
        self._client = client
        self._max_pages = max_pages

    def pages(self, path, params):
        url, query, number = path, params, 0
        while True:
            data = self._client.get_json(url, query)
            number += 1
            yield number, data

            next_url = data.get("next_url")
            if not next_url:
                return
            if self._max_pages is not None and number >= self._max_pages:
                return
            url, query = next_url, None  # next_url already contains the filters and cursor