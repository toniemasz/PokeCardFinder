# PokeCardsFinder — instrukcje dla agenta

- Zacznij od [mapy projektu](PROJECT_MAP.md). Instalację i uruchomienie opisuje [README](README.md), a model i pochodzenie danych [MODEL_DANYCH.md](MODEL_DANYCH.md).
- Przed testami uzyskaj zgodę użytkownika, jeśli sam ich nie zlecił. Dotyczy to również kontroli opisanych poniżej.

Cel zespołu to 100 punktów i wszystkie obowiązki przy możliwie prostej implementacji. Zachowaj wartość danych dla kolekcjonera i możliwość samodzielnej obrony kodu.

## Zakres i koszt pracy

- Ustal cel i wcześniejsze decyzje. Przy prośbie o analizę lub plan nie wdrażaj zmian. Przy samodzielnej nauce podaj jeden krok i poczekaj.
- Zacznij od `PROJECT_MAP.md` w katalogu głównym. Zlokalizuj moduły, sprawdź `git status --short` i lokalne zmiany. Przed edycją zawsze sprawdź właściwy kod. Czytaj tylko potrzebne fragmenty wymagań, dokumentacji, kodu, testów i danych. Unikaj pełnych przeglądów repozytorium, zbędnych wywołań i powtórek. Wykorzystuj aktualne wyniki, analizy i kod.
- Gdy brakuje mapy, utwórz ją z rzeczywistego stanu projektu. Zwięźle wskaż ścieżki, odpowiedzialności, kluczowe funkcje i klasy, zależności, przepływ danych, relacje modeli, eksperymenty, testy i komendy. Pomiń plany, powtórzenia, pobrane dane, środowisko, cache i pliki generowane. Po istotnych zmianach struktury, modułów, modeli lub funkcji popraw tylko dotknięte sekcje. Bez generatora.
- Zmieniaj wyłącznie to, czego wymaga zadanie. Oszczędzaj tokeny bez uszczerbku dla jakości, bezpieczeństwa, poprawności, testów i kontroli wymagań.
- Drobne decyzje podejmuj samodzielnie. Przed istotną zmianą zakresu, architektury, technologii, źródeł, schematu lub strategii punktowej, ciężką zależnością albo ryzykiem utraty danych wyjaśnij skutki i uzyskaj zgodę, o ile jej brak. Dla schematu pokaż pola, typy, źródła, relacje, NULL i wpływ migracji.

## Kryteria

- Oficjalne warunki z `REQUIREMENTS.md` mają pierwszeństwo. Uwzględnij przypisy i zasady dodatkowe. Brak dokumentu zgłoś bez zgadywania. Oddziel obowiązki, opcje punktowane i prace technicznie konieczne. Dobieraj funkcje według korzyści punktowej względem pracy z testami i demonstracją. Zakończ dobór po osiągnięciu celu.
- Sprawdź warunki łączne, wykluczenia, progi, limity, pomiary i przeliczenie zespołowe. Licz unikalne dokumenty i faktyczne użycie cech. Oddziel plan od zweryfikowanego szacunku. W istniejącej dokumentacji aktualizuj tylko właściwe kryteria, dowody, braki i punkty. Statusy to niezrealizowane, częściowo zrealizowane, zaimplementowane, zweryfikowane i wymagające wyjaśnienia. Punkty uzasadnij testem, pomiarem lub demonstracją.

## Implementacja

- Zachowaj Django MVT, jedną aplikację `cards`, SQLite, cienkie widoki i dziedziczone szablony. W `cards/services/` rozdzielaj według potrzeb dane, preprocessing, indeksowanie, wyszukiwanie i podpowiedzi. Import i budowę indeksów uruchamiaj jawnie komendami Django. Bez pobierania i przebudowy przy starcie ani zewnętrznych API w wyszukiwaniu.
- Pisz kod po angielsku zgodnie z PEP 8, KISS, DRY i YAGNI. Preferuj proste funkcje, standardowe Django, operacje zbiorcze ORM, pandas i gotowe biblioteki dopuszczone kryteriami. Aktualizuj `requirements.txt`. Waliduj dane i obsługuj realne błędy. Wyjaśniaj istotne decyzje. Unikaj zbędnych warstw, klas, osobnego frontendu i infrastruktury. Pomysły poza zakresem tylko uzasadnij.

## Dane

- Dobieraj pola i ceny z rzeczywistych źródeł według jakości, aktualności, pokrycia, możliwości łączenia i użyteczności w aplikacji. Sprawdź warunki API, limity i dostęp zbiorczy. Używaj lokalnych plików, pobieraj tylko braki lub zlecone aktualizacje. Przetwarzaj w pamięci. Zapisuj bezpośrednio do SQLite w transakcji. Zapewnij powtarzalność importu bez duplikatów i sprawdź, które rekordy zastępuje.
- Zachowaj cały katalog Pokémon TCG Data, źródłowe ID, warianty, wydania i przedruki. Usuwaj wyłącznie duplikaty. Stosuj zweryfikowane korekty i wyjątki z analizy. Dopasuj TCGdex po znormalizowanym zestawie, numerze i tytule, nigdy po samej nazwie. PokéAPI łącz po National Pokédex. Dopuszczaj wiele gatunków lub brak relacji. Braki i niejednoznaczności pozostaw puste (NULL).
- Sprawdź wszystkie źródła cen, w tym Cardmarket i TCGplayer. Brak ceny odróżniaj od zera. Rozróżniaj rynek, walutę, miarę, okres, datę, wykończenie oraz cenę karty i wariantu. Porównuj spójne wartości. Nie zakładaj unikalności `variantId`, nie przenoś kwot między wariantami ani nie twórz historii ze średnich.

## Wyszukiwanie i weryfikacja

- Dobieraj algorytmy i zapis indeksów do kryteriów i pomiarów. Określ dokument, pola i wagi. Spójnie przetwarzaj dokumenty i zapytania, chroniąc nazwy, symbole i numery. Stosuj wspólny interfejs modeli zwracający stabilne ID i ocenę. ORM ma zachować ranking bez duplikatów. Filtry nie zastępują modeli.
- W interfejsie pokaż wdrożone funkcje, zapytanie, wyniki, zdjęcia, różnice wydań, ceny i braki. Uwzględnij pusty wynik.
- W notebookach używaj krótkich komórek pandas i Markdown bez `display()`. Pokaż rekordy, problem, uzasadnioną zmianę oraz pomiary przed i po. Sprawdź konkretne pary dopasowań i wyjątki. Uruchom zmieniony notebook od początku.
- Wywołuj modele z serwisów. Porównuj je na tym samym korpusie, zapytaniach i ocenach przy tej samej głębokości wyników. Oddziel strojenie od testu. Zapisz parametry, definicję trafności, agregację i warunki pomiaru czasu. Zweryfikuj sekcję 16 i wybrane rozszerzenia. Nie wymyślaj ocen ani wyników. Wskaż braki uniemożliwiające pomiar.
- Uruchom adekwatne kontrole Django, w tym zgodność migracji po zmianie modeli. Zależnie od zadania sprawdź powtórny import w bazie testowej, relacje, ceny, indeksy, kolejność, operatory, filtry, sugestie i widoki. Łącz znane przypadki z rzeczywistymi danymi.
- Sprawdź diff. Chroń zmiany i wkład obu osób. Nie wykonuj destrukcyjnych operacji Git. Commit i wysyłka wymagają zgody. Wyklucz dane, bazę i środowisko z Git. Stosuj przenośne ścieżki względem projektu i zapewnij odtwarzalność.
- Pisz krótko po polsku. Podaj zmiany, pliki, sposób sprawdzenia, istotne kryteria, wyniki i pominięte kontrole, ograniczenia i własne decyzje. Przed oddaniem sprawdź wszystkie obowiązki i punkty. Na obronę prześledź obliczenia dla zapytania i efekt zmiany kodu.

## Nazewnictwo, dokumentacja i testy

- Zawsze stosuj pojedynczy prefiks `_` dla wewnętrznych funkcji i metod, także zagnieżdżonych. Zachowuj nazwy wymagane przez Django oraz mechanizm wykrywania testów.
- Dokumentuj po polsku wyłącznie publiczny interfejs. Na początku modułu lub w pierwszej komórce notebooka umieść docstring `'''` z przeznaczeniem i krótkim opisem wszystkich publicznych funkcji i metod.
- Pod każdym publicznym `def` umieść docstring `'''` w stylu Django. Zacznij od podsumowania. Po pustej linii opisz w razie potrzeby argumenty, wynik, skutki uboczne i wyjątki. Bez komentarzy `#`, powtarzania sygnatury i oczywistości.
- Pisz krótko, w punktach. Aktualizuj opisy wraz z kodem.
- Nie uruchamiaj testów bez wiedzy użytkownika. Jeśli użytkownik ich nie zlecił, najpierw podaj zakres i uzyskaj zgodę.
