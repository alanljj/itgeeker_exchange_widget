import requests
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import logging

from .config import CACHE_DIR, load_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

FRANKFURTER_API = "https://api.frankfurter.app"
EXCHANGE_RATE_API = "https://api.exchangerate-api.com/v4/latest"

CACHE_EXPIRY_SECONDS = 300


class RateFetcher:
    def __init__(self):
        self.cache = {}
        self.last_fetch = {}
        self.config = load_config()
        self.fallback_mode = False

    def fetch(self, base: str, target: str) -> Optional[dict]:
        cache_key = f"{base}_{target}"

        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]

        try:
            if not self.fallback_mode:
                rate_data = self._fetch_frankfurter(base, target)
            else:
                rate_data = self._fetch_exchange_rate_api(base, target)

            if rate_data:
                self.cache[cache_key] = rate_data
                self.last_fetch[cache_key] = datetime.now()
                self._save_cache(cache_key, rate_data)
                return rate_data
        except Exception as e:
            logger.error(f"Fetch rate failed: {e}")
            self.fallback_mode = True

        cached = self._load_cache(cache_key)
        if cached:
            return cached

        return None

    def _fetch_frankfurter(self, base: str, target: str) -> Optional[dict]:
        url = f"{FRANKFURTER_API}/latest?from={base}&to={target}"

        try:
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return None

            data = response.json()
            rate = data.get("rates", {}).get(target)

            if not rate:
                return None

            prev_rate = self._get_previous_rate(base, target)

            return {
                "base": base,
                "target": target,
                "rate": rate,
                "prev_rate": prev_rate,
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Frankfurter fetch error: {e}")
            return None

    def _fetch_exchange_rate_api(self, base: str, target: str) -> Optional[dict]:
        url = f"{EXCHANGE_RATE_API}/{base}"

        try:
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return None

            data = response.json()
            rate = data.get("rates", {}).get(target)

            if not rate:
                return None

            return {
                "base": base,
                "target": target,
                "rate": rate,
                "prev_rate": rate,
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Exchange rate API error: {e}")
            return None

    def _get_previous_rate(self, base: str, target: str) -> Optional[float]:
        url = f"{FRANKFURTER_API}/{(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')}?from={base}&to={target}"

        try:
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return None
            data = response.json()
            return data.get("rates", {}).get(target)
        except Exception:
            return None

    def _is_cache_valid(self, cache_key: str) -> bool:
        if cache_key not in self.last_fetch:
            return False

        elapsed = (datetime.now() - self.last_fetch[cache_key]).total_seconds()
        return elapsed < CACHE_EXPIRY_SECONDS

    def _save_cache(self, cache_key: str, data: dict):
        cache_file = CACHE_DIR / f"{cache_key}.json"
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except Exception as e:
            logger.error(f"Save cache failed: {e}")

    def _load_cache(self, cache_key: str) -> Optional[dict]:
        cache_file = CACHE_DIR / f"{cache_key}.json"
        if not cache_file.exists():
            return None

        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def clear_cache(self):
        for cache_file in CACHE_DIR.glob("*.json"):
            try:
                cache_file.unlink()
            except Exception:
                pass
        self.cache.clear()
        self.last_fetch.clear()


def calculate_change(current: float, previous: float) -> dict:
    if not previous or previous == 0:
        return {"change": 0, "change_pct": 0}

    change = current - previous
    change_pct = (change / previous) * 100

    return {"change": round(change, 4), "change_pct": round(change_pct, 2)}
