from massive_lakehouse.paginator import CursorPaginator


class FakeClient:
    def __init__(self, payloads):
        self.payloads = list(payloads)
        self.calls = []

    def get_json(self, url, params=None):
        self.calls.append((url, params))
        return self.payloads.pop(0)


def test_follows_next_url_until_done():
    client = FakeClient([{"results": [1], "next_url": "https://x/next?cursor=a"}, {"results": [2]}])
    pages = list(CursorPaginator(client).pages("/path", {"limit": 1}))
    assert [number for number, _ in pages] == [1, 2]
    assert client.calls[1] == ("https://x/next?cursor=a", None)


def test_max_pages_stops_early():
    client = FakeClient([{"results": [1], "next_url": "u1"}, {"results": [2], "next_url": "u2"}])
    assert len(list(CursorPaginator(client, max_pages=1).pages("/p", {}))) == 1