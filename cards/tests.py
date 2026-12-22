'''
Testy dopasowania kart i powtarzalności importu.

MatchingTests sprawdza dopasowania kart, warianty i brakujące ceny.
ImportTests sprawdza powtórny zapis katalogu w bazie testowej.
'''

from datetime import date
from decimal import Decimal

import pandas as pd
from django.test import SimpleTestCase, TestCase

from cards.management.commands.import_data import save_catalog
from cards.models import Card, CardPrice, CardVariant
from cards.services.data import match_cards, prices, variants


class MatchingTests(SimpleTestCase):
    def test_padding_variants_and_ambiguous_reprints(self):
        '''
        Sprawdza zgodność H01 z H1 i zakodowanego znaku zapytania oraz
        wykluczenie wariantu 19a i nierozróżnialnych części LEGEND.
        '''
        sets = pd.DataFrame({
            "id": ["sm2", "me55c", "ex10", "ecard3"],
            "name": [
                "Guardians Rising", "30th Celebration: Classic Collection",
                "Unseen Forces", "Skyridge",
            ],
        })
        title = "Darkrai & Cresselia LEGEND"
        cards = pd.DataFrame([
            ("sm2-19", "sm2", "Alolan Sandshrew", "19", "Mizue"),
            ("sm2-19a", "sm2", "Alolan Sandshrew", "19a", "Hideki Ishikawa"),
            ("me55c-99", "me55c", title, "99", "Noriko Takaya, Shinji Higuchi"),
            ("me55c-100", "me55c", title, "100", "Noriko Takaya, Shinji Higuchi"),
            ("ex10-?", "ex10", "Unown", "?", "Kyoko Koizumi"),
            ("ecard3-H1", "ecard3", "Alakazam", "H1", "Kimiya Masago"),
        ], columns=["id", "set_id", "name", "number", "artist"])
        dex = [
            {"id": "sm2-19", "localId": "19", "name": "Alolan Sandshrew"},
            {"id": "exu-%3F", "localId": "%3F", "name": "Unown"},
            {"id": "ecard3-H01", "localId": "H01", "name": "Alakazam"},
        ]
        for number in ("019", "020"):
            dex.append({
                "id": f"30th-c-{number}", "localId": number, "name": title,
                "illustrator": "Shinji Higuchi + Noriko Takaya",
            })
        dex_sets = sets.replace({"me55c": "30th-c"})
        self.assertEqual(match_cards(cards, sets, dex, dex_sets).to_dict(), {
            "sm2-19": "sm2-19", "ex10-?": "exu-%3F", "ecard3-H1": "ecard3-H01",
        })

    def test_zero_is_not_missing(self):
        '''
        Sprawdza, czy brak ceny jest pomijany, a zgłoszona cena 0 EUR
        pozostaje przypisana do wykończenia holo.
        '''
        rows = list(prices({
            "cardmarket": {"unit": "EUR", "low": None, "trend-holo": 0},
            "tcgplayer": None,
        }))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["amount"], Decimal("0"))
        self.assertEqual(rows[0]["finish"], "holo")

    def test_variant_id_alone_does_not_identify_a_printing(self):
        '''
        Sprawdza, czy usunięcie duplikatu zachowuje różne wykończenia o tym
        samym ID.
        '''
        normal = {"variantId": "generated", "type": "normal", "size": "standard"}
        reverse = dict(normal, type="reverse")
        rows = variants({"variants_detailed": [normal, reverse, normal]})
        self.assertEqual([fields["type"] for fields, _ in rows], ["normal", "reverse"])


class ImportTests(TestCase):
    def test_repeat_import_preserves_card_and_variant_prices(self):
        '''
        Sprawdza, czy po drugim imporcie pozostają powiązanie z gatunkiem i
        dwie osobne ceny o tej samej wartości dla karty i wariantu.
        '''
        sets = pd.DataFrame([{
            "id": "base1", "name": "Base", "series": "Base", "total": 102,
            "release_date": date(1999, 1, 9),
        }])
        cards = pd.DataFrame([{
            "id": "base1-4", "set_id": "base1", "tcgdex_id": "base1-4",
            "name": "Charizard", "number": "4", "category": "Pokémon",
        }])
        species = pd.DataFrame([{
            "id": 6, "name": "Charizard", "identifier": "charizard",
            "generation": 1, "is_legendary": False, "is_mythical": False,
        }])
        links = pd.DataFrame([{"card_id": "base1-4", "species_id": 6}])
        pricing = {"cardmarket": {"unit": "EUR", "idProduct": 273699, "avg": 375.08}}
        market = {"base1-4": {
            "pricing": pricing,
            "variants_detailed": [{"type": "holo", "pricing": pricing}],
        }}
        for _ in range(2):
            save_catalog(sets, cards, species, pd.DataFrame(), links, market)
        self.assertEqual(Card.objects.get().species.get().pk, 6)
        self.assertEqual(CardVariant.objects.count(), 1)
        self.assertEqual(CardPrice.objects.count(), 2)
        self.assertEqual(CardPrice.objects.filter(variant__isnull=True).count(), 1)
        self.assertEqual(CardVariant.objects.get().prices.get().amount, Decimal("375.08"))
