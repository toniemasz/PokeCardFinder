# PokeCardsFinder

## Import i przepływ danych

`cards/management/commands/import_data.py` → `Command.handle()` wywołuje `load_catalog()` i `save_catalog()`. Po zatwierdzeniu transakcji uruchamia `import_price_history` i uzupełnia teksty przez `download_texts()`. Opcja `--texts-only` pomija zapis katalogu i ceny.

| Etap | Gdzie szukać |
|---|---|
| Pobieranie i odczyt | `cards/services/data.py` → `_download_pokemon_tcg`, `_download_pokeapi`, `_load_tcgdex`, `_download_details` korzystają z lokalnych źródeł i uzupełniają braki. |
| Teksty | `download_texts` uzupełnia JSON kart i CSV PokéAPI. `cards/services/articles.py` → `download_articles` zapisuje listy generacji i artykuły w `data/wikipedia/` poza bazą. |
| Przygotowanie | W tym samym module `load_catalog` łączy wyniki `_prepare_sets`, `_prepare_cards` i `_prepare_species`. |
| Integracja | `match_cards` korzysta z `_map_sets` i dopasowuje TCGdex do katalogu Pokémon TCG. `_species_links` ustala powiązania z PokéAPI. |
| Zapis | W komendzie `save_catalog` aktualizuje katalog przez ORM i zastępuje opisy oraz relacje w transakcji. `_save_market` używa `variants` i `prices` z serwisu do odtworzenia wariantów i cen. |

## SQLite i Django

`cards/models.py` definiuje relacje. Szczegóły mapowania źródeł zawiera `MODEL_DANYCH.md`.

- `Series` 1:N `CardSet` 1:N `Card`. Kluczem karty jest ID Pokémon TCG, a `tcgdex_id` jest opcjonalne i unikalne.
- `Card` M:N `PokemonSpecies` przez `CardSpecies` z unikalną parą kluczy. `PokemonSpecies` 1:N `SpeciesDescription`.
- `Card` 1:N `CardVariant` i 1:N `CardPrice`. Cena wskazuje kartę i opcjonalnie jej wariant.

`pokecardsfinder/settings.py` konfiguruje aplikację `cards`, SQLite, `templates/` i `static/`.

## Katalog kart

- `pokecardsfinder/urls.py` łączy adresy z `cards/views.py` i udostępnia `/admin/`.
- `/` → `card_list` → `templates/cards/list.html`. Django dzieli katalog na strony po 50 kart. Parametr `page` wskazuje stronę. Wyszukiwarka i filtry są nieaktywne. Brak indeksowania.
- `/karty/<card_id>/` → `card_detail` → `templates/cards/detail.html`. Widok pobiera kartę, zestaw, serię i ceny przez `cards/services/price_history.py` → `card_prices`. Powrót zachowuje stronę i wskazuje kartę.
- `cards/management/commands/import_price_history.py` scala dzienne trendy Cardmarket w `data/cardmarket/` według ID produktu. `templates/cards/price_history.html` wyświetla lokalne wykresy SVG i tabele.
- `cards/services/price_updates.py` → `schedule_price_update` sprawdza aktualność przy wejściu na listę i szczegóły. Wątek z blokadą pliku odświeża oba rynki co 24 h, uzupełniając historię Cardmarket. `daily_prices` odczytuje `data/daily_prices/`. Ceny z importu w SQLite pozostają jako zapasowe.
- `templates/base.html` zawiera wspólny nagłówek. W `templates/cards/` znajdują się też fragmenty ilustracji, rzadkości i paginacji. Style i grafiki interfejsu są w `static/cards/`. Ilustracje kart przeglądarka pobiera z adresów zapisanych w bazie.

## Analiza i testy

- `cards/management/commands/describe_cards.py` i notebook 03 korzystają z `cards/services/illustrations.py`. `scan_card` pobiera obraz, `caption_card` zapisuje opis Qwen. Komenda zbiera wyniki w `data/card_descriptions/qwen35-4b-mlx-4bit/cards.jsonl` według ID karty, bez zmian SQLite.

- `notebooks/01_data_analysis.ipynb` korzysta z odczytu Pokémon TCG z `cards/services/data.py`. Pokazuje eksperymenty z normalizacją, dopasowania i wyjątki.
- `notebooks/02_species_sources.ipynb` porównuje 20 gatunków z SQLite (tylko odczyt) z zapisanymi obserwacjami z Wikipedii. Mierzy wpływ źródeł na dopasowanie haseł.
- `notebooks/03_card_descriptions.ipynb` zestawia 50 skanów z opisami Qwen3.5-4B MLX 4-bit. Zapisuje wyniki w `data/card_descriptions/qwen35-4b-mlx-4bit/generated/` poza SQLite.
- `cards/tests.py` → `MatchingTests` sprawdza dopasowania, warianty i ceny. `ImportTests` sprawdza ponowny zapis katalogu i przypisanie cen.

## Polecenia z katalogu projektu

`Dockerfile` instaluje zależności, a przy starcie wykonuje migracje i uruchamia serwer deweloperski. `compose.yaml` montuje projekt jako `/app`. Uruchomienie przez `docker compose up --build -d` opisuje [README](README.md).

`manage.py` uruchamia polecenia Django. Dane przygotowuje się po migracjach.

```bash
python manage.py migrate
python manage.py import_data
python manage.py runserver
```

Kontrola konfiguracji i testy to `python manage.py check` oraz `python manage.py test cards`.
