import asyncio
from converters import CurrencyConverter

def main():    
    try:
        amount = float(input('Введите значение в USD: \n'))
    except ValueError:
        print("Некорректный ввод. Пожалуйста, введите число.")
        return
    
    currencies = ["RUB", "EUR", "GBP", "CNY"]
    for currency in currencies:
        converter = CurrencyConverter(currency)
        try:
            converted_amount = converter.convert(amount)
            print(f"{amount} USD to {currency}: {converted_amount:.2f}")
        except ValueError as e:
            print(f"Ошибка конвертации для {currency}: {e}")

if __name__ == "__main__":
    main()