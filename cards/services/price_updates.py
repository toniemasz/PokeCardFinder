'''
Dzienne ceny Cardmarket i TCGplayer.

schedule_price_update zleca pobranie danych w tle po upływie 24 godzin.
daily_prices odczytuje lokalne notowania jednego produktu i wykończenia.
'''

import json
import logging
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from threading import Thread
from time import time
from urllib.error import HTTPError
from urllib.request import urlopen

from django.conf import settings
from django.core.files import locks
from django.core.management import call_command
from django.db import connections

from cards.models import CardPrice


DIRECTORY = settings.BASE_DIR / "data" / "daily_prices"
SOURCE = "https://raw.githubusercontent.com/ZyzyThePizi/pokemon-price-data/main/prices"
FILES = {"tcgplayer": "tcgplayer.json", "cardmarket": "latest.json"}
FINISHES = {
    "n": "normal", "h": "holofoil", "r": "reverse-holofoil",
    "1n": "1st-edition", "1h": "1st-edition-holofoil",
}
logger = logging.getLogger(__name__)


def _download(filename):
    with urlopen(f"{SOURCE}/{filename}", timeout=20) as response:
        return json.load(response)


def _quotes(market, data):
    fields = data["fields"]
    if market == "cardmarket":
        day = datetime.fromisoformat(data["sourceCreatedAt"]).date().isoformat()
        columns = [fields.index(key) for key in ("idProduct", "trend", "trendHolo")]
        for row in data["rows"]:
            product, regular, foil = (row[i] for i in columns)
            yield product, "trend", day, regular
            yield product, "trend-holo", day, foil
    else:
        if data["currency"] != "USD":
            raise ValueError("Nieoczekiwana waluta TCGplayer.")
        day = datetime.fromisoformat(data["generatedAt"]).date().isoformat()
        columns = [fields.index(key) for key in ("product", "sub", "market")]
        for row in data["rows"]:
            product, sub, amount = (row[i] for i in columns)
            yield product, FINISHES.get(sub, sub), day, amount


def _path(market, product):
    return DIRECTORY / f"{market}-{product % 100}.json"


def _update(market, data):
    products = set(CardPrice.objects.filter(
        platform=market, variant__isnull=True, product_id__isnull=False,
        price_type__in=["trend", "marketPrice"],
    ).values_list("product_id", flat=True))
    groups = defaultdict(dict)
    for product, key, day, amount in _quotes(market, data):
        if product not in products or not key or amount is None:
            continue
        if type(amount) not in (int, float) or amount < 0:
            raise ValueError("Niepoprawna cena.")
        groups[_path(market, product)][f"{product}:{key}"] = (day, amount)
    if not groups:
        raise ValueError("Brak pasujących cen.")

    for path, updates in groups.items():
        saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        for key, (day, amount) in updates.items():
            prices = saved.setdefault(key, {})
            if market == "tcgplayer" and prices:
                if day < max(prices):
                    continue
                prices.clear()
            prices[day] = amount
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(saved, allow_nan=False), encoding="utf-8")
        tmp.replace(path)


def _update_cardmarket(data):
    latest = datetime.fromisoformat(data["sourceCreatedAt"]).date()
    marker = DIRECTORY / "last-date"
    if marker.exists():
        previous = date.fromisoformat(marker.read_text(encoding="utf-8"))
    else:
        history = settings.BASE_DIR / "data" / "cardmarket"
        sample = next(history.glob("*.json"), None)
        previous = date.min
        if sample:
            rows = json.loads(sample.read_text(encoding="utf-8"))
            previous = max(
                (date.fromisoformat(row[0]) for series in rows.values() for row in series),
                default=date.min,
            )
    if latest < previous:
        return
    if (latest - previous).days > 14:
        call_command("import_price_history", refresh=True)
    else:
        day = previous + timedelta(days=1)
        while day < latest:
            try:
                snapshot = _download(f"{day:%Y/%m/%d}.json")
            except HTTPError as exc:
                if exc.code != 404:
                    raise
                call_command("import_price_history", refresh=True)
                break
            if datetime.fromisoformat(snapshot["sourceCreatedAt"]).date() != day:
                raise ValueError("Niezgodna data notowania Cardmarket.")
            _update("cardmarket", snapshot)
            day += timedelta(days=1)
    _update("cardmarket", data)
    marker.write_text(latest.isoformat(), encoding="utf-8")


def _recent(path, seconds):
    return path.exists() and time() - path.stat().st_mtime < seconds


def _due(market):
    return not _recent(DIRECTORY / f"{market}.ok", 86400) and not _recent(
        DIRECTORY / f"{market}.attempt", 900
    )


def _refresh():
    try:
        DIRECTORY.mkdir(parents=True, exist_ok=True)
        with (DIRECTORY / "update.lock").open("a+b") as lock:
            if not locks.lock(lock, locks.LOCK_EX | locks.LOCK_NB):
                return
            for market in FILES:
                if not _due(market):
                    continue
                (DIRECTORY / f"{market}.attempt").touch()
                try:
                    data = _download(FILES[market])
                    if market == "cardmarket":
                        _update_cardmarket(data)
                    else:
                        _update(market, data)
                    (DIRECTORY / f"{market}.ok").touch()
                except Exception:
                    logger.exception("Nie udało się odświeżyć cen %s.", market)
    finally:
        connections.close_all()


def schedule_price_update():
    '''
    Uruchamia aktualizację po pierwszym wejściu od upływu doby.

    Blokada pliku jest wspólna dla procesów aplikacji. Po błędzie danego
    rynku kolejne wejście może ponowić próbę po 15 minutach.
    '''
    if any(_due(market) for market in FILES):
        Thread(target=_refresh, name="price-update", daemon=True).start()


def daily_prices(price):
    '''Zwraca daty i kwoty dla produktu, rynku i wykończenia wskazanej ceny.'''
    if not price.product_id:
        return {}
    key = price.price_type if price.platform == "cardmarket" else price.finish
    path = _path(price.platform, price.product_id)
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file, parse_float=Decimal, parse_int=Decimal)
        rows = data.get(f"{price.product_id}:{key}", {})
        return {date.fromisoformat(day): amount for day, amount in rows.items()}
    except (OSError, ValueError):
        return {}
