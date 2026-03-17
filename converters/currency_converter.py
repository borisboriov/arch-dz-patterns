from abc import ABC, abstractmethod


class CurrencyConverter(ABC):
    """Abstract base for USD converters. Each subclass handles one target currency."""

    @abstractmethod
    def convert(self, amount: float) -> float:
        pass
