import logging

from converters import UsdCnyConverter, UsdEurConverter, UsdGbpConverter, UsdRubConverter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


def main():
    amount = int(input("Введите значение в USD: \n"))

    converters = {
        "RUB": UsdRubConverter(),
        "EUR": UsdEurConverter(),
        "GBP": UsdGbpConverter(),
        "CNY": UsdCnyConverter(),
    }

    for currency, converter in converters.items():
        print(f"{amount} USD to {currency}: {converter.convert(amount)}")


if __name__ == "__main__":
    main()
