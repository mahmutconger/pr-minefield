from enum import Enum


class Currency(str, Enum):
    TRY = "TRY"
    USD = "USD"
    EUR = "EUR"


class MoneyFormatter:
    SYMBOLS = {Currency.TRY: "₺", Currency.USD: "$", Currency.EUR: "€"}

    def __init__(self, currency: Currency) -> None:
        self.symbol = self.SYMBOLS[currency]

    def format(self, cents: int) -> str:
        return f"{self.symbol}{cents // 100}.{cents % 100:02d}"
