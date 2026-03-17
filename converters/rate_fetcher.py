import json
import logging
import os
import time

import requests


class RateFetcher:
    """Fetches USD exchange rates from the API with retry logic and file-based caching.

    Single Responsibility: this class is the only place that knows how to
    obtain rates — all converters delegate to it instead of duplicating the logic.
    """

    API_URL = "https://api.exchangerate-api.com/v4/latest/USD"

    def __init__(
        self,
        max_retries: int = 3,
        retry_delay: float = 2,
        cache_file: str = "exchange_rates.json",
        cache_expiry: int = 3600,
    ):
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.cache_file = cache_file
        self.cache_expiry = cache_expiry
        self.logger = logging.getLogger(__name__)

    def fetch(self) -> dict:
        """Return rates dict, using cache when fresh, otherwise fetching from API."""
        rates = self._load_from_cache()
        if rates:
            return rates
        return self._fetch_with_retry()

    # ------------------------------------------------------------------
    # Cache helpers
    # ------------------------------------------------------------------

    def _load_from_cache(self) -> dict | None:
        if not os.path.exists(self.cache_file):
            return None
        try:
            with open(self.cache_file, "r") as f:
                data = json.load(f)
            if time.time() - data["timestamp"] < self.cache_expiry:
                return data["rates"]
        except (json.JSONDecodeError, KeyError):
            self.logger.warning("Invalid cache file. Will fetch from API.")
        return None

    def _save_to_cache(self, rates: dict) -> None:
        try:
            with open(self.cache_file, "w") as f:
                json.dump({"timestamp": time.time(), "rates": rates}, f)
        except IOError as e:
            self.logger.warning("Error saving rates to cache: %s", e)

    # ------------------------------------------------------------------
    # Network helper
    # ------------------------------------------------------------------

    def _fetch_with_retry(self) -> dict | None:
        for attempt in range(self.max_retries):
            try:
                response = requests.get(self.API_URL, timeout=10)
                response.raise_for_status()
                rates = response.json()["rates"]
                self._save_to_cache(rates)
                return rates
            except requests.exceptions.RequestException as e:
                self.logger.error(
                    "Request failed (attempt %d/%d): %s",
                    attempt + 1,
                    self.max_retries,
                    e,
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
            except (json.JSONDecodeError, KeyError) as e:
                self.logger.error("Error processing JSON response: %s", e)
                return None

        self.logger.error("Max retries reached. Unable to fetch rates.")
        return None
