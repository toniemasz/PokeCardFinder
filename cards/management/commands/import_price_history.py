'''
Import dziennych notowań Cardmarket z archiwum pokemon-price-data.

Command.add_arguments udostępnia lokalny ZIP i odświeżanie danych.
Command.handle zapisuje historię produktów z katalogu bez zmian w SQLite.
'''

import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
from zipfile import BadZipFile, ZipFile

from django.core.management.base import BaseCommand, CommandError

from cards.models import CardPrice
from cards.services.price_history import HISTORY_DIR


ARCHIVE_URL = (
    "https://github.com/ZyzyThePizi/pokemon-price-data/archive/refs/heads/main.zip"
)


def _products():
    products = defaultdict(set)
    ids = CardPrice.objects.filter(
        platform="cardmarket", variant__isnull=True, product_id__isnull=False,
        currency="EUR", price_type="trend",
    ).values_list("product_id", flat=True).distinct()
    for product_id in ids:
        products[product_id % 1000].add(str(product_id))
    return products


def _extract(archive, products, directory):
    manifest = json.loads(archive.read("pokemon-price-data-main/prices/manifest.json"))
    fields = manifest["historyFields"]
    indices = [fields.index(name) for name in ("date", "trend", "trendHolo")]
    if manifest["shardCount"] != 1000:
        raise ValueError("Nieznany podział plików historii.")

    count = 0
    for shard, ids in products.items():
        data = json.loads(archive.read(f"pokemon-price-data-main/history/{shard}.json"))
        saved = HISTORY_DIR / f"{shard}.json"
        history = json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else {}
        for product_id in ids.intersection(data):
            rows = {row[0]: row for row in history.get(product_id, [])}
            for row in data[product_id]:
                day, regular, foil = (row[i] for i in indices)
                date.fromisoformat(day)
                for amount in (regular, foil):
                    if amount is None:
                        continue
                    if type(amount) not in (int, float) or amount < 0:
                        raise ValueError(f"Niepoprawna cena produktu {product_id}.")
                previous = rows.get(day, [day, None, None])
                rows[day] = [
                    day,
                    regular if regular is not None else previous[1],
                    foil if foil is not None else previous[2],
                ]
            if rows:
                history[product_id] = sorted(rows.values())
                count += 1
        (directory / f"{shard}.json").write_text(
            json.dumps(history, separators=(",", ":"), allow_nan=False),
            encoding="utf-8",
        )
    return count


class Command(BaseCommand):
    help = "Pobiera dzienne ceny Cardmarket dla produktów zapisanych w katalogu."

    def add_arguments(self, parser):
        '''Pozwala użyć pobranego pliku ZIP lub zastąpić lokalne notowania.'''
        parser.add_argument("--archive", type=Path, help="Lokalny ZIP z GitHub.")
        parser.add_argument("--refresh", action="store_true", help="Odśwież archiwum.")

    def handle(self, *args, **options):
        '''
        Przygotowuje pliki historii po sprawdzeniu całego archiwum.

        Bez opcji --refresh zachowuje istniejące pliki. Błędy odczytu
        archiwum przerywają import przed zastąpieniem notowań.
        '''
        products = _products()
        if not products:
            raise CommandError("Brak produktów Cardmarket. Uruchom import_data.")
        if not options["refresh"]:
            products = {
                k: v for k, v in products.items()
                if not (HISTORY_DIR / f"{k}.json").exists()
            }
        if not products:
            self.stdout.write("Historia już istnieje. Odśwież ją opcją --refresh.")
            return

        HISTORY_DIR.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=HISTORY_DIR) as tmp:
            directory = Path(tmp)
            path = options["archive"]
            try:
                if path is None:
                    self.stdout.write("Pobieranie archiwum Cardmarket…")
                    path = directory / "archive.zip"
                    urlretrieve(ARCHIVE_URL, path)
                with ZipFile(path) as archive:
                    count = _extract(archive, products, directory)
            except (BadZipFile, OSError, LookupError, TypeError, ValueError) as exc:
                raise CommandError(f"Błąd archiwum Cardmarket: {exc}") from exc
            if not count:
                raise CommandError("Brak pasujących produktów w archiwum.")
            for shard in products:
                name = f"{shard}.json"
                (directory / name).replace(HISTORY_DIR / name)
        self.stdout.write(f"Produkty z historią cen: {count}")
