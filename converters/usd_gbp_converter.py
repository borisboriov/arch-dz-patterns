from .currency_converter import CurrencyConverter
from .rate_fetcher import RateFetcher


class UsdGbpConverter(CurrencyConverter):
    def __init__(self, rate_fetcher: RateFetcher = None):
        self._rates = (rate_fetcher or RateFetcher()).fetch()

    def convert(self, amount: float) -> float:
        return amount * self._rates["GBP"]
