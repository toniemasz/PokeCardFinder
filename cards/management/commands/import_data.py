'''
Import katalogu do bazy Django.

Command.add_arguments udostępnia tryb pobierania samych tekstów.
Command.handle uzupełnia teksty i opcjonalnie importuje katalog oraz ceny.
save_catalog zapisuje komplet danych w jednej transakcji.
'''

from itertools import batched

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cards.models import (
    Card,
    CardPrice,
    CardSet,
    CardSpecies,
    CardVariant,
    PokemonSpecies,
    Series,
    SpeciesDescription,
)
from cards.services.data import download_texts, load_catalog, prices, variants


def _records(model, frame):
    rows = frame.astype(object).where(frame.notna(), None).to_dict("records")
    return [model(**row) for row in rows]


def _upsert(model, frame):
    model.objects.bulk_create(
        _records(model, frame),
        update_conflicts=True,
        unique_fields=["id"],
        update_fields=[f.name for f in model._meta.fields if not f.primary_key],
        batch_size=500,
    )


def _save_market(market, progress):
    done = 0
    if progress and market:
        progress("Warianty i ceny", done, len(market))
    for batch in batched(market.items(), 250):
        printings = []
        quotes = []
        for card_id, detail in batch:
            for fields, pricing in variants(detail):
                variant = CardVariant(card_id=card_id, **fields)
                printings.append(variant)
                quotes.append((card_id, variant, pricing))
            quotes.append((card_id, None, detail.get("pricing")))
        CardVariant.objects.bulk_create(printings, batch_size=500)
        rows = [
            CardPrice(card_id=card_id, variant=variant, **price)
            for card_id, variant, pricing in quotes
            for price in prices(pricing)
        ]
        CardPrice.objects.bulk_create(rows, batch_size=500)
        done += len(batch)
        if progress:
            progress("Warianty i ceny", done, len(market))


@transaction.atomic
def save_catalog(sets, cards, species, descriptions, links, market, *, progress=None):
    '''
    Zapisuje wynik load_catalog() w jednej transakcji.

    Dla importowanych gatunków zastępuje opisy, a dla kart odtwarza
    powiązania, warianty i ceny. Przy ponownym imporcie ID wariantów i cen
    mogą się zmienić.

    Opcjonalna funkcja progress otrzymuje nazwę etapu, liczbę przetworzonych
    kart i ich łączną liczbę w danym etapie.
    '''
    Series.objects.bulk_create(
        [Series(name=name) for name in sets.series.unique()], ignore_conflicts=True
    )
    series_ids = dict(Series.objects.values_list("name", "pk"))
    sets = sets.assign(series_id=sets.series.map(series_ids)).drop(columns="series")
    _upsert(CardSet, sets)
    _upsert(PokemonSpecies, species)
    _upsert(Card, cards)

    SpeciesDescription.objects.filter(species_id__in=species.id.tolist()).delete()
    SpeciesDescription.objects.bulk_create(_records(SpeciesDescription, descriptions))
    done = 0
    if progress and len(cards):
        progress("Odświeżanie danych kart", done, len(cards))
    for ids in batched(cards.id, 500):
        CardSpecies.objects.filter(card_id__in=ids).delete()
        CardPrice.objects.filter(card_id__in=ids).delete()
        CardVariant.objects.filter(card_id__in=ids).delete()
        done += len(ids)
        if progress:
            progress("Odświeżanie danych kart", done, len(cards))
    CardSpecies.objects.bulk_create(_records(CardSpecies, links))
    _save_market(market, progress)


class Command(BaseCommand):
    help = "Importuje katalog, ceny i brakujące teksty kart oraz gatunków."

    def add_arguments(self, parser):
        '''Pozwala pobrać same pliki tekstowe bez modyfikacji bazy danych.'''
        parser.add_argument(
            "--texts-only", action="store_true",
            help="Uzupełnij tylko pliki Pokémon TCG, PokéAPI i Wikipedii.",
        )

    def _progress(self, label, done, total):
        if not self.stdout.isatty() and done not in (0, total):
            return
        filled = 24 * done // total
        bar = "=" * filled + "-" * (24 - filled)
        line = f"{label} [{bar}] {100 * done // total:3d}% {done}/{total}"
        if self.stdout.isatty():
            self.stdout.write("\r" + line, ending="\n" if done == total else "")
        else:
            self.stdout.write(line)
        self.stdout.flush()

    def handle(self, *args, **options):
        '''
        Uzupełnia pliki tekstowe, a w pełnym trybie także katalog i ceny.

        Historia korzysta z zapisanych ID produktów. Jej pobieranie odbywa
        się po zatwierdzeniu transakcji, więc błąd nie wycofa katalogu.
        Raport obejmuje całą bazę i liczy kartę raz w każdej grupie
        niezależnie od liczby gatunków i cen.
        '''
        errors = []
        if not options["texts_only"]:
            try:
                self._import_catalog()
            except CommandError as exc:
                errors.append(str(exc))

        self.stdout.write("Uzupełnianie plików tekstowych...")
        errors.extend(download_texts(progress=self._progress))
        if errors:
            raise CommandError("\n".join(errors) + "\nZachowano pobrane pliki.")
        self.stdout.write("Pliki tekstowe uzupełnione.")

    def _import_catalog(self):
        self.stdout.write("Wczytywanie i dopasowanie źródeł...")
        catalog = load_catalog(progress=self._progress)

        self.stdout.write("Zapis katalogu, wariantów i cen...")
        save_catalog(*catalog, progress=self._progress)
        del catalog

        self.stdout.write("Historia cen Cardmarket...")
        try:
            call_command("import_price_history", stdout=self.stdout, stderr=self.stderr)
        except CommandError as exc:
            raise CommandError(
                f"Katalog zapisano. Nie udało się uzupełnić historii cen. {exc}\n"
                "Ponów tylko ten etap przez python manage.py import_price_history."
            ) from exc

        for model in (
            Series, CardSet, Card, PokemonSpecies, SpeciesDescription,
            CardSpecies, CardVariant, CardPrice,
        ):
            self.stdout.write(f"{model.__name__}: {model.objects.count()}")
        matched = Card.objects.filter(tcgdex_id__isnull=False)
        linked = Card.objects.filter(species__isnull=False).distinct()
        priced = CardPrice.objects.values("card_id").distinct().count()
        self.stdout.write(f"Karty z TCGdex: {matched.count()}")
        self.stdout.write(f"Karty bez TCGdex: {Card.objects.count() - matched.count()}")
        self.stdout.write(f"Karty z gatunkiem: {linked.count()}")
        self.stdout.write(f"Trzy źródła: {linked.filter(tcgdex_id__isnull=False).count()}")
        self.stdout.write(f"Karty z cenami: {priced}")
