'''
Historia cen produktów Cardmarket.

card_prices wybiera notowania karty oraz oddzielne wykresy dla dostępnych
wykończeń. Odczytuje wyłącznie lokalne dane.
'''

import json
from datetime import date
from decimal import Decimal

from django.conf import settings

from .price_updates import daily_prices


HISTORY_DIR = settings.BASE_DIR / "data" / "cardmarket"


def _history(product_id):
    path = HISTORY_DIR / f"{product_id % 1000}.json"
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file, parse_float=Decimal, parse_int=Decimal)
            return data.get(str(product_id), [])
    except (OSError, ValueError):
        return []


def _chart(points):
    if len(points) < 2:
        return None

    first, last = min(points), max(points)
    low, high = min(points.values()), max(points.values())
    if low == high:
        margin = max(Decimal("0.01"), high / 10)
        low, high = max(0, low - margin), high + margin

    path = []
    previous = None
    for day, amount in sorted(points.items()):
        x = 400 * (day - first).days / (last - first).days
        y = 130 * (high - amount) / (high - low)
        connected = previous and (day - previous).days == 1
        command = "L" if connected else "M"
        path.append(f"{command}{x:.2f},{y:.2f}" + ("" if connected else "h0"))
        previous = day
    return {
        "path": " ".join(path),
        "low": low,
        "high": high,
        "first": first,
        "last": last,
        "latest": points[last],
        "points": sorted(points.items(), reverse=True),
    }


def _finish_label(variants, price):
    linked = [
        v for v in variants
        if (v.third_party or {}).get("cardmarket") == price.product_id
    ]
    candidates = linked or [
        v for v in variants if not (v.third_party or {}).get("cardmarket")
    ]
    finishes = {v.type for v in candidates if v.type in {"normal", "holo", "reverse"}}
    if price.price_type == "trend-holo":
        if len(finishes) < 2:
            return None
        return "Foliowana" if "normal" in finishes else "Dodatkowa folia"

    label = "Zwykła" if "normal" in finishes else "Produkt podstawowy"
    if len(linked) == 1 and linked[0].subtype:
        label += " · " + linked[0].subtype.replace("-", " ").title()
    return label


def card_prices(card):
    '''
    Zwraca ceny całej karty i historię trendu Cardmarket w EUR.

    Łączy datowane notowania po ID produktu. Pokazuje dodatkowy trend-holo
    tylko dla produktów z różnymi wykończeniami. Nie rozstrzyga, czy folia
    jest typu holo czy reverse. Do wykresu potrzeba co najmniej dwóch dat.
    '''
    variants = list(card.variants.all())
    prices = card.prices.filter(
        variant__isnull=True, price_type__in=["trend", "trend-holo", "marketPrice"]
    ).order_by("platform", "finish")

    quotes = []
    charts = []
    histories = {}
    for price in prices:
        points = daily_prices(price)
        if price.platform == "cardmarket" and price.product_id and price.currency == "EUR":
            if price.product_id not in histories:
                histories[price.product_id] = _history(price.product_id)
            for day, regular, foil in histories[price.product_id]:
                amount = regular if price.price_type == "trend" else foil
                if amount is not None:
                    points.setdefault(date.fromisoformat(day), amount)
        if points:
            latest = max(points)
            if not price.updated_at or latest >= price.updated_at.date():
                price.updated_at = latest
                price.amount = points[latest]
        if price.platform == "tcgplayer":
            quotes.append((price, price.finish))
            continue
        label = _finish_label(variants, price)
        if not label:
            continue
        quotes.append((price, label))
        if not price.product_id or price.currency != "EUR":
            continue
        chart = _chart(points)
        if chart:
            chart.update(
                label=label, product_id=price.product_id, foil=bool(price.finish)
            )
            charts.append(chart)
    return quotes, charts
