import logging
import time

import requests

logger = logging.getLogger(__name__)

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class MassiveClient:
    """Calls the Massive API: adds the key, throttles, retries temporary failures."""

    def __init__(
        self,
        api_key,
        base_url="https://api.massive.com",
        max_retries=3,
        backoff_seconds=5,
        min_interval_seconds=13,
        timeout=30,
    ):
        self._api_key = api_key
        self._base_url = base_url
        self._max_retries = max_retries
        self._backoff_seconds = backoff_seconds
        self._min_interval = min_interval_seconds
        self._timeout = timeout
        self._last_call = None

    def get_json(self, url_or_path, params=None):
        url = url_or_path if url_or_path.startswith("http") else self._base_url + url_or_path
        query = dict(params or {})
        query["apiKey"] = self._api_key

        for attempt in range(self._max_retries + 1):
            self._throttle()
            try:
                response = requests.get(url, params=query, timeout=self._timeout)
            except (requests.ConnectionError, requests.Timeout) as exc:
                reason = type(exc).__name__
            else:
                if response.status_code == 200:
                    return response.json()
                if response.status_code not in RETRYABLE_STATUS:
                    raise RuntimeError(f"HTTP {response.status_code}: not retryable")
                reason = f"HTTP {response.status_code}"

            if attempt == self._max_retries:
                raise RuntimeError(f"Gave up after {self._max_retries} retries ({reason})")
            wait = self._backoff_seconds * 2**attempt
            logger.warning("%s; retry %d/%d in %ss", reason, attempt + 1, self._max_retries, wait)
            time.sleep(wait)

    def _throttle(self):
        """Keep at least min_interval seconds between calls (free tier: 5 per minute)."""
        if self._last_call is not None:
            wait = self._min_interval - (time.monotonic() - self._last_call)
            if wait > 0:
                time.sleep(wait)
        self._last_call = time.monotonic()