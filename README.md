# PokeCardsFinder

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

- Pierwszy import wymaga internetu. Po zapisie katalogu w SQLite automatycznie pobiera [historię Cardmarket](https://github.com/ZyzyThePizi/pokemon-price-data) do `data/cardmarket/` (ZIP ok. 552 MB, po imporcie ok. 38 MB).
- Jeśli pobieranie historii się nie uda, ponów tylko ten krok przez `python manage.py import_price_history`.
- Pierwsze wejście do katalogu lub szczegółów po 24 h uruchamia w tle aktualizację cen Cardmarket i TCGplayer. Do zakończenia pobierania widać ostatnie znane ceny. Po błędzie kolejna próba jest możliwa po 15 minutach.
- Historia Cardmarket uzupełnia się z plików dziennych. Po ponad 14 dniach przerwy lub braku pliku dziennego aplikacja pobiera pełny ZIP. Dla TCGplayer aktualizowana jest tylko bieżąca cena.
- Historię odświeżysz przez `python manage.py import_price_history --refresh`. Możesz dodać `--archive ścieżka/do/main.zip`, aby użyć lokalnego ZIP-a.
- Do wyświetlania ilustracji kart potrzebny jest internet.
