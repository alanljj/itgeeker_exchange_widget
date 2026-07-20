from .config import (
    DEFAULT_CURRENCIES,
    load_currencies,
    save_currencies,
    CURRENCIES_FILE,
)


class CurrencyManager:
    def __init__(self):
        self.currencies = load_currencies()

    def get_enabled_currencies(self) -> dict:
        return {
            code: info
            for code, info in self.currencies.items()
            if info.get("enabled", True)
        }

    def add_currency(self, code: str, name: str, symbol: str):
        if code not in self.currencies:
            self.currencies[code] = {"name": name, "symbol": symbol, "enabled": True}
            save_currencies(self.currencies)
            return True
        return False

    def remove_currency(self, code: str):
        if code in self.currencies:
            del self.currencies[code]
            save_currencies(self.currencies)
            return True
        return False

    def set_enabled(self, code: str, enabled: bool):
        if code in self.currencies:
            self.currencies[code]["enabled"] = enabled
            save_currencies(self.currencies)
            return True
        return False

    def update_currency(self, code: str, name: str = None, symbol: str = None):
        if code in self.currencies:
            if name:
                self.currencies[code]["name"] = name
            if symbol:
                self.currencies[code]["symbol"] = symbol
            save_currencies(self.currencies)
            return True
        return False

    def get_all_currencies(self) -> dict:
        return self.currencies.copy()

    def reload(self):
        self.currencies = load_currencies()
