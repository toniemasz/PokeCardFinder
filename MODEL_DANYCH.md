# Model danych katalogu kart Pokémon

Katalog zawiera wszystkie **20 776 kart Pokémon TCG**. Każda karta występuje w tabeli `cards_card` raz. **17 513 kart** ma zarówno powiązanie z gatunkiem w PokéAPI, jak i odpowiednik w TCGdex.

## Łączenie źródeł

- **Pokémon TCG** dostarcza karty i zestawy. Część ID przed ostatnim myślnikiem wskazuje zestaw, np. `sv1-1` → `sv1`.
- **PokéAPI** dostarcza dane gatunków. Numery z `nationalPokedexNumbers` wskazują `PokemonSpecies.id`. Błędne lub niepełne powiązania podlegają kontroli według nazwy gatunku i numerów Pokédex w TCGdex. Jedna karta może przedstawiać kilka gatunków.
- **TCGdex** dostarcza identyfikatory kart, warianty i ceny. Dopasowanie opiera się na zestawie, numerze i nazwie. Różnice zapisu, np. `sv1-1` i `sv01-001`, są pomijane przy porównaniu. Przy innej numeracji przedruków decydują zestaw, tytuł i ilustrator.

## Modele Django i tabele SQLite

| Model | Tabela | Wiersze | Zawartość i powiązania |
|---|---|---:|---|
| `Series` | `cards_series` | 17 | Unikalna nazwa serii. |
| `CardSet` | `cards_cardset` | 177 | Zestaw, data wydania i liczba kart. `series_id` → `Series.id`. |
| `Card` | `cards_card` | 20 776 | ID Pokémon TCG, nazwa, numer, kategoria, typy, rzadkość, ilustrator, opis i grafiki. `set_id` → `CardSet.id`, opcjonalne `tcgdex_id`. |
| `PokemonSpecies` | `cards_pokemonspecies` | 1 025 | Gatunek, generacja, kolor, siedlisko i flagi. `id` to numer National Pokédex. |
| `CardSpecies` | `cards_cardspecies` | 17 681 | Unikalna para `card_id` → `Card.id` i `species_id` → `PokemonSpecies.id`. |
| `SpeciesDescription` | `cards_speciesdescription` | 9 514 | Angielski opis i lista wersji gry. `species_id` → `PokemonSpecies.id`. |
| `CardVariant` | `cards_cardvariant` | 34 980 | Wydanie, rozmiar, folia, stemple, ID źródłowe i produkty rynkowe. `card_id` → `Card.id`. |
| `CardPrice` | `cards_cardprice` | 812 657 | Kwota, waluta, rynek, rodzaj ceny i data. `card_id` → `Card.id`, opcjonalne `variant_id` → `CardVariant.id`. |

Ceny obejmują 20 292 karty. Cardmarket podaje EUR, a TCGplayer USD. Kwoty przypisane do karty mają `variant_id = NULL`. Ten sam produkt może występować przy kilku wariantach.

## Historia cen Cardmarket

- Po wejściu na stronę aplikacja sprawdza osobno dla każdego rynku, czy od aktualizacji minęły 24 godziny. W tle pobiera z pokemon-price-data pliki `latest.json` i `tcgplayer.json`. Aktualizuje w `data/daily_prices/` wyłącznie notowania produktów na poziomie karty. Nie zmienia cen wariantów w SQLite.
- Dla Cardmarket porównuje daty publikacji. Do 14 dni przerwy uzupełnia dane z plików dziennych, a po dłuższej przerwie lub HTTP 404 dla dnia scala pełne archiwum. TCGplayer jest dopasowywany według ID produktu i wykończenia, bez odtwarzania historii.
- `import_price_history` odczytuje [archiwum pokemon-price-data](https://github.com/ZyzyThePizi/pokemon-price-data) i zapisuje lokalne pliki JSON poza SQLite. Kluczem jest `CardPrice.product_id` dla Cardmarket na poziomie karty. Wiersz zawiera datę, `trend` i `trendHolo` w EUR.
- Każdy wykres wymaga dwóch różnych dat. Brak notowania przerywa linię. Zero pozostaje wartością. Średnie z 1, 7 i 30 dni nie są punktami historii.
- Dodatkową serię foliowaną pokazujemy tylko przy różnych wykończeniach w danych TCGdex. Pierwszeństwo mają wydruki z dokładnym ID produktu. Przy braku powiązania sprawdzamy tylko wydruki bez ID Cardmarket. Samo pole `trendHolo` nie identyfikuje konkretnego wydruku.
- Dla `base1-102` produkt `273797` odpowiada Water Energy Unlimited. Wydruki Shadowless mają inne ID produktu. Zdjęcie katalogowe może przedstawiać inny wydruk.

## Pokrycie katalogu po połączeniu

| Powiązanie z PokéAPI | Z ID TCGdex | Bez ID TCGdex | Razem |
|---|---:|---:|---:|
| Z gatunkiem | 17 513 | 30 | 17 543 |
| Bez gatunku | 3 202 | 31 | 3 233 |
| **Razem** | **20 715** | **61** | **20 776** |

**Brak gatunku** oznacza brak wiersza w `CardSpecies`. Dotyczy 2 835 kart Trainer, 397 kart Energy i karty Buried Fossil. Po `LEFT JOIN` pole `species_id` ma wartość `NULL`.

**Brak odpowiednika w TCGdex** oznacza `Card.tcgdex_id = NULL`. Dla 55 wariantów brakuje osobnego ID, 4 karty mają po dwóch kandydatów a/b, a 2 części LEGEND są nierozróżnialne.

## Import

```bash
python manage.py migrate
python manage.py import_data
```

[Import](cards/management/commands/import_data.py) korzysta z lokalnych plików w `data/pokemon_tcg/`, `data/pokeapi/` i `data/tcgdex/`. Plik `sets.json` zawiera listę zestawów, a `cards.json` listę kart uzupełnianą o potrzebne szczegóły.

Ponowny import wykorzystuje zapisane odpowiedzi, więc ceny pochodzą z ostatniego pobrania. Dla importowanych kart bieżące warianty i ceny są zastępowane w jednej transakcji. Ich wewnętrzne ID mogą się zmienić. [Notebook](notebooks/01_data_analysis.ipynb) służy do porównania mapowań i próbki 28 kart.
