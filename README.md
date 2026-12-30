# PokeCardsFinder

## Docker Compose

1. Uruchom Docker Desktop i w katalogu projektu wykonaj `docker compose up --build -d`.
2. Otwórz [katalog kart](http://127.0.0.1:8000/).
3. Jeśli katalog jest pusty, wykonaj `docker compose exec web python manage.py import_data` i odśwież stronę.

- Kolejne uruchomienie — `docker compose up -d`. Zatrzymanie — `docker compose down`.
- Kontener korzysta z lokalnej bazy `db.sqlite3` i katalogu `data/`.
- Po zmianie zależności ponownie użyj `docker compose up --build -d`.

## Bez Dockera

1. Zainstaluj Python 3.13 i otwórz terminal w katalogu projektu.
2. Utwórz i aktywuj środowisko.
   - macOS / Linux
     ```bash
     python3.13 -m venv .venv
     source .venv/bin/activate
     ```
   - Windows (PowerShell)
     ```powershell
     py -3.13 -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
3. Zainstaluj zależności, utwórz bazę i pobierz dane.
   ```bash
   python -m pip install -r requirements.txt
   python manage.py migrate
   python manage.py import_data
   ```
4. Uruchom `python manage.py runserver` i otwórz [katalog kart](http://127.0.0.1:8000/).

## Uzupełnianie tekstów

- Pełny `import_data` pobiera też teksty. Aby uzupełnić same pliki bez zapisu do SQLite i pobierania cen, uruchom `python manage.py import_data --texts-only`.
- W Dockerze użyj `docker compose exec web python manage.py import_data --texts-only`. Po zmianie zależności przebuduj obraz.
- `data/pokemon_tcg/cards/en/` zawiera teksty z kart według ID, w tym dostępne `flavorText`, ataki, umiejętności i reguły. Brak opisów tła ilustracji.
- `data/pokeapi/` zawiera opisy Pokédex, cechy, formy, typy, ewolucje i umiejętności.
- `data/wikipedia/` zawiera angielskie tabele generacji I–IX oraz wstępy i opisy projektu z rozpoznanych artykułów. [Warunki Wikipedii](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use).
- Po przerwaniu ponów `--texts-only`. Ukończone pliki pozostają na dysku. HTTP 403 oznacza odmowę dostępu, a przy 429 odczekaj czas podany w `Retry-After`, jeśli jest dostępny.

## Opisy ilustracji kart

- Uruchom lokalnie na Macu z Apple Silicon po imporcie katalogu. Model Qwen3.5-4B MLX 4-bit wymaga około 3 GB na dysku. Zależności AI zainstaluj raz przez `python -m pip install -r requirements-ai.txt`.
- Jedna karta — `python manage.py describe_cards --card-id me55-48`.
- Kolejne 5 prób — `python manage.py describe_cards --limit 5`.
- Cały katalog — `python manage.py describe_cards`. Zatrzymaj przez Ctrl+C i ponów tę samą komendę. Niedokończona karta zostanie przetworzona ponownie.
- Po każdej karcie zapisuje się JSON w `data/card_descriptions/qwen35-4b-mlx-4bit/generated/`. Notebook i komenda korzystają z tego samego katalogu. Zachowaj go do wznowienia. Skrypt pomija gotowe opisy przy zgodnym ID, URL, modelu i poleceniu, bez ponownego pobrania obrazu.
- Po zakończeniu lub Ctrl+C przekaż plik `data/card_descriptions/qwen35-4b-mlx-4bit/cards.jsonl`, np. jako załącznik GitHub Release. Odtworzysz go bez AI i sieci przez `python manage.py describe_cards --export-only`.
- Każdy wiersz to osobny JSON. Łącz `card_id` z `Card.id`. Pole `sha256` identyfikuje pobrany skan. Opisy AI mają `verified: false`. Plik można czytać bez modelu. Aplikacja nie importuje go automatycznie.

## Dane i ceny

- W Dockerze dodaj `docker compose exec web` przed poniższymi poleceniami.
- Pierwszy import wymaga internetu. Po zapisie katalogu w SQLite automatycznie pobiera [historię Cardmarket](https://github.com/ZyzyThePizi/pokemon-price-data) do `data/cardmarket/` (ZIP ok. 552 MB, po imporcie ok. 38 MB).
- Jeśli pobieranie historii się nie uda, ponów tylko ten krok przez `python manage.py import_price_history`.
- Pierwsze wejście do katalogu lub szczegółów po 24 h uruchamia w tle aktualizację cen Cardmarket i TCGplayer. Do zakończenia pobierania widać ostatnie znane ceny. Po błędzie kolejna próba jest możliwa po 15 minutach.
- Historia Cardmarket uzupełnia się z plików dziennych. Po ponad 14 dniach przerwy lub braku pliku dziennego aplikacja pobiera pełny ZIP. Dla TCGplayer aktualizowana jest tylko bieżąca cena.
- Historię odświeżysz przez `python manage.py import_price_history --refresh`. Możesz dodać `--archive ścieżka/do/main.zip`, aby użyć lokalnego ZIP-a.
- Do wyświetlania ilustracji kart potrzebny jest internet.
