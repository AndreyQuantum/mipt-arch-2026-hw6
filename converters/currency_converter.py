import requests
import json
import logging
import time
import os

class CurrencyConverter:
    def __init__(self, target_currency, api_url="https://api.exchangerate-api.com/v4/latest/USD", 
                 max_retries=3, retry_delay=2, cache_file="exchange_rates.json", cache_expiry=3600):
        self.target_currency = target_currency
        self.api_url = api_url
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.cache_file = cache_file
        self.cache_expiry = cache_expiry
        self.logger = self._setup_logger()
        self.rates = self.get_rates()

    def _setup_logger(self):
        logger = logging.getLogger("CurrencyConverter")
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            ch = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            ch.setFormatter(formatter)
            logger.addHandler(ch)
        return logger

    def get_rates(self):
        rates = self._load_from_cache()
        if rates:
            return rates

        rates = self._fetch_rates_with_retries()
        if rates:
            self._save_to_cache(rates)
            
        return rates


    def _load_from_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    data = json.load(f)
                    if time.time() - data['timestamp'] < self.cache_expiry:
                        return data['rates']
            except (json.JSONDecodeError, KeyError):
                self.logger.warning("Invalid cache file. Fetching from API.")
        return None


    def _fetch_rates_with_retries(self):
        for attempt in range(self.max_retries):
            try:
                return self._fetch_rates_once()
            except requests.exceptions.RequestException as e:
                self.logger.error(f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    self.logger.error("Max retries reached. Unable to fetch rates.")
                    return None
            except (json.JSONDecodeError, KeyError) as e:
                self.logger.error(f"Error processing JSON response: {e}")
                return None
        return None

    def _fetch_rates_once(self):
        response = requests.get(self.api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data['rates']

    def _save_to_cache(self, rates):
        try:
            data = {'timestamp': time.time(), 'rates': rates}
            with open(self.cache_file, 'w') as f:
                json.dump(data, f)
        except IOError as e:
            self.logger.error(f"Error saving to cache: {e}")

    def convert(self, amount):
        if not self.rates:
            raise ValueError("Exchange rates are not available.")
        if self.target_currency not in self.rates:
            raise ValueError(f"Target currency {self.target_currency} is not supported.")
        return amount * self.rates[self.target_currency]