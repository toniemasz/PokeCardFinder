# Wymagania projektu — Systemy wyszukiwawcze

Projekt: PokeCardsFinder. Zespół dwuosobowy.

## Jak interpretować wymagania

Oficjalne kryteria poniżej mają pierwszeństwo. Katalog punktowanych funkcjonalności nie jest listą wszystkich obowiązkowych funkcji. Wybieraj najprostszy zestaw kryteriów zapewniający docelową punktację.

Wymogi obowiązkowe: minimum 10 rzeczywiście wykorzystywanych cech, brak gotowych zbiorów z samouczków, porównanie minimum dwóch modeli rankingowych, ewaluacja na zapytaniach testowych zgodnie z sekcją 16, widoczny wkład obu osób w Git oraz znajomość matematyki i możliwość modyfikacji własnego kodu na obronie.

Dla dwóch osób: punkty indywidualne = min(60, punkty projektu / 2 × 1,2). Ocena 5,0 od 90 punktów projektu, maksimum 60 punktów na osobę od 100 punktów projektu, przed ewentualną korektą indywidualną.

## Plan zespołu

- Sekcja 1 — Docker Compose dla Django i SQLite. Po wdrożeniu wyszukiwania dodajemy automatyczne testy wejścia i wyjścia w pytest. Łącznie +2 pkt po spełnieniu obu warunków, co podnosi plan ze 100 do 102 pkt.

# Oficjalne kryteria punktacji

Systemy wyszukiwawcze • projekt zaliczeniowy
                                                                       Maksymalny wynik: 60 pkt / osobę
Kryteria zaliczenia projektu Zespoły: 1 – 3 osoby

     Dwupoziomowa punktacja zagadnień (wersja bazowa + wersja rozszerzona):
      Bazowe     — zagadnienia podstawowe wynikające z bazowego zakresu kursu i pierwotnych kryteriów
     (pula bazowa: 140 pkt).
      Rozszerzone — nowsze i rozbudowane zagadnienia wykraczające poza wariant podstawowy (np.
     Elasticsearch, Okapi BM25, ANN, wyszukiwanie hybrydowe, Learning to Rank, Grounded RAG, analiza
     skupień, systemy rekomendujące). Punkty rozszerzone ( +pkt ) sumują się z punktami za wersję
     bazową do wysokości limitu danej sekcji (łączna pula katalogu: 288 pkt).

## 1. Aplikacja webowa i architektura systemu – maks. 16 pkt:
(bazowe do 10 pkt • rozszerzone do +6 pkt)

- Bazowe Biblioteka Django / Flask / FastAPI (backend aplikacji webowej / REST API z wydzielonym
     interfejsem użytkownika i prezentacją wyników wyszukiwania) – 10 pkt. (rozłączne z punktem poniżej)
- Bazowe Biblioteka Dash / Streamlit / Gradio (interaktywny interfejs wyszukiwawczy z listą
     wyników) – 6 pkt.
- Rozszerzone OpenAPI z walidacją schematów i dynamicznym podświetlaniem dopasowanych
     fragmentów w wynikach (snippet highlighting – +2 pkt ), konteneryzacja (Docker / docker-
     compose ) z automatycznymi testami Input/Output (pytest – +2 pkt ) oraz telemetria opóźnień
     potoku wyszukiwania SLA (percentyle P50 / P95 / P99 w ms – +2 pkt ) – łącznie
      maks. +6 pkt.

## 2. Wielkość i przechowywanie analizowanego zbioru danych – maks. 20 pkt: 1
(bazowe do 13 pkt • rozszerzone do +9 pkt)

- Bazowe Wielkość analizowanego korpusu (wybór jednego progu bazowego): 1.000 – 9.999
     rekordów/dokumentów – 3 pkt; 10.000 – 25.000 rekordów/dokumentów – 5 pkt; ponad
      25.000 rekordów/dokumentów – 7 pkt.
- Rozszerzone Duża skala kolekcji (dodatkowo ponad próg 25.000 ): 50.000 – 150.000
     rekordów/dokumentów – +2 pkt (łącznie 9 pkt za wielkość); ponad 150.000 rekordów/
     dokumentów (lub ponad 300.000 indeksowanych fragmentów chunks z indeksowaniem
     przyrostowym) – +4 pkt (łącznie 11 pkt za wielkość).
- Bazowe Przechowywanie wykorzystywanego zbioru danych w relacyjnej bazie danych (np. SQLite)
     – 6 pkt.
- Rozszerzone Znormalizowany schemat w serwerowej lub analitycznej bazie danych (PostgreSQL,
     DuckDB) z indeksami B-Tree / GIN – +2 pkt oraz wykorzystanie dedykowanej bazy
     wektorowej (np. Qdrant, Milvus, Weaviate, pgvector) – +3 pkt (baza wektorowa rozłączna z
     dedykowaną sekcją Elasticsearch poniżej).

## 3. Dodatkowe unikatowe cechy w zbiorze danych dla rekordów – maks. 8 pkt:
(bazowe do 6 pkt • rozszerzone do +2 pkt)

- Bazowe Dodatkowe unikatowe cechy/atrybuty rekordów w zbiorze danych – maks. 6 pkt ( 0,5
    pkt za każdą cechę od jedenastej).
- Rozszerzone Cechy inżynierskie wyliczane algorytmicznie na etapie indeksowania i
    wykorzystywane w rankingu (np. indeks czytelności, gęstość słów kluczowych/encji, wskaźnik
    świeżości, długość znormalizowana) – maks. +2 pkt ( +0,5 pkt za każdą wyliczaną cechę).

## 4. Różnorodność zasobów z danymi – maks. 12 pkt:             (bazowe do 9 pkt • rozszerzone do +3 pkt)

- Bazowe Wykorzystanie niezależnych zasobów danych (np. stat.gov.pl , Wikipedia, Wikidane,
    DBpedia, OpenAlex) – maks. 9 pkt ( 3 pkt za każde unikatowe źródło).
- Rozszerzone Integracja źródeł heterogenicznych wymagających ujednolicenia odmiennych
    struktur (np. łączenie API REST, dokumentów PDF/XML z ISAP/ELI , raportów ESPI i tabel
    statystycznych we wspólny schemat) – maks. +3 pkt ( +1 pkt za każde heterogeniczne źródło).

## 5. Polepszenie jakości danych, łączenie źródeł oraz deduplikacja – maks. 12 pkt:
(bazowe do 7 pkt • rozszerzone do +5 pkt)

- Bazowe Łączenie danych z różnych pól/źródeł/tabel bazy danych ( 1 pkt za każdą polepszoną
    unikatową cechę/pole, do 5 pkt) oraz eliminacja dokładnych duplikatów (skróty MD5/SHA-256 ) i
    podstawowy w-shingling (2 pkt) – łącznie maks. 7 pkt.
- Rozszerzone Skalowalne wykrywanie bliskich duplikatów (near-duplicates) za pomocą algorytmów
    MinHash (LSH) lub 64-bitowego SimHash (odległość Hamminga) oraz rozmyte łączenie encji (Entity
    Resolution) – maks. +5 pkt.

## 6. Parsowanie stron HTML, wyrażeń regularnych oraz Web Crawling – maks. 12 pkt:
(bazowe do 8 pkt • rozszerzone do +4 pkt)

- Bazowe Parsowanie drzewa DOM stron HTML z użyciem bibliotek (np. Beautiful Soup, lxml –
     1 pkt za każdą regułę/szablon, do 4 pkt) oraz ekstrakcja ustrukturyzowanych pól z tekstu za
    pomocą wyrażeń regularnych ( re – 0,5 pkt za każdy nietrywialny wzór, do 4 pkt) – łącznie
    maks. 8 pkt.
- Rozszerzone Etyczny crawler sieciowy respektujący standard robots.txt (RFC 9309), politykę
    opóźnień (Politeness / Rate-Limiting) i kanonizację adresów URL ( +2 pkt ) oraz automatyczne
    usuwanie szumu nawigacyjnego (boilerplate removal: Trafilatura, Playwright, Apache Tika) i ochrona
    wzorców przed ReDoS ( +2 pkt ) – łącznie maks. +4 pkt.

## 7. Filtry w wynikach wyszukiwania oraz język zapytań – maks. 14 pkt:
(bazowe do 6 pkt • rozszerzone do +8 pkt)

- Bazowe Możliwość wykorzystania filtrów w wynikach wyszukiwania (lista rozwijana, przycisk
    opcji, przełączniki – 1 pkt za każdy filtr, do 4 pkt) oraz podstawowe zapytania boolowskie ( AND ,
     OR , NOT – 2 pkt) – łącznie maks. 6 pkt.
- Rozszerzone Dynamiczna nawigacja fasetowa z przeliczaniem liczników trafień (facet counts w
    trybie pre-/post-filtering – +3 pkt ) oraz formalny parser języka zapytań obsługujący frazy dokładne
     "..." , zapytania polowe ( pole:wartość ) i operator bliskości pozycyjnej NEAR/k ( +5 pkt ) –
    łącznie maks. +8 pkt.

## 8. Indeksowanie dokumentów i nadawanie wag termom – maks. 28 pkt: 2
(bazowe do 14 pkt • rozszerzone do +14 pkt)

- Bazowe Własny indeks odwrotny (plik inwersyjny) oraz indeks pozycyjny dla fraz – 5 pkt.
- Rozszerzone Optymalizacja przecięć list postingowych (Skip Pointers / Block-Max WAND),
    indeksowanie blokowe na dysku ( BSBI / SPIMI ) oraz binarna kompresja list publikacji ( d-gaps +
    Variable Byte / Elias-γ / Roaring Bitmaps) z pomiarem stopnia kompresji – +4 pkt.
- Bazowe Klasyczny model wag TF-IDF (tf · idf oraz ważenie strefowe np. tytuł/treść), klasyczny
    model probabilistyczny BIR (wagi RSJ) lub podstawowy QLM z wygładzaniem Jelineka–Mercera (λ)
    – 4 pkt.
- Rozszerzone Standard przemysłowy Okapi BM25 / wielopolowy BM25F (ze strojeniem
    parametrów k1, b), QLM z adaptacyjnym wygładzaniem Dirichleta (μ) lub wyuczone reprezentacje
    rzadkie SPLADE – +4 pkt.
- Bazowe Wykorzystanie osadzeń statycznych (Word2Vec CBOW/Skip-gram, GloVe, fastText),
    zapis wektorów na dysku oraz wyszukiwanie dokładne w FAISS ( IndexFlatIP / IndexFlatL2 ) –
    5 pkt.
- Rozszerzone Kontekstowe osadzenia zdań i akapitów (Bi-Encoder, np. SBERT , BGE-M3 ,
     multilingual-e5 , Polish-RoBERTa – +3 pkt ) oraz przybliżone indeksy ANN (grafy HNSW /
    kwantyzacja IVF-PQ / int8 w FAISS) z analizą kompromisu Recall@10 vs. czas zapytania i pamięć
    RAM ( +3 pkt ) – łącznie maks. +6 pkt.

## 9. Wdrożenie i konfiguracja silnika Elasticsearch / OpenSearch – maks. 18 pkt:
(bazowe wdrożenie do 6 pkt • rozszerzone do +12 pkt)

- Bazowe Uruchomienie instancji Elasticsearch (np. w Dockerze z integracją przez elasticsearch-py
    / elasticsearch-dsl), masowe załadowanie korpusu ( _bulk API) oraz podstawowe wyszukiwanie
    pełnotekstowe ( match , multi_match ) z filtrami – 6 pkt.
- Rozszerzone Jawna definicja schematu Index Mappings (rozróżnienie pól text vs keyword z
     doc_values , multi-fields , obiekty nested – +2,5 pkt ) oraz własny potok analizy dla
    polszczyzny (Custom Analyzer: char_filter , wtyczka Stempel / Morfologik , graf synonimów
     synonym_graph – +2,5 pkt ) – łącznie maks. +5 pkt.
- Rozszerzone Zaawansowane zapytania Query DSL (rozdzielenie bool.must/should od
    buforowanego bool.filter , match_phrase ze slop , fuzziness: "AUTO" , modyfikacja
    rankingu przez function_score – +3,5 pkt ) oraz analityka wielowymiarowa i hybryda w
    Elasticsearch 8.x+ (agregacje aggs z post_filter , highlight , natywne knn HNSW + BM25
    łączone przez rrf retriever / ELSER – +3,5 pkt ) – łącznie maks. +7 pkt.

## 10. Podobieństwo termów i rozumienie zapytań (Query Understanding) – maks. 14 pkt:
(bazowe do 6 pkt • rozszerzone do +8 pkt)

- Bazowe Korekta błędów pisowni z wykorzystaniem odległości Levenshteina / Damerau–
    Levenshteina (lub LCS/Hamminga – 3 pkt) oraz podobieństwo znakowych k-gramów ze
    współczynnikiem Jaccarda (3 pkt) – łącznie maks. 6 pkt.
- Rozszerzone Kontekstowa korekta pisowni w modelu zaszumionego kanału P(q | c)·P(c) lub
    algorytmy fonetyczne Soundex / Metaphone ( +2 pkt ); obsługa wieloznaczników ( * ) przez indeks
    Permuterm lub automaty skończone KMP / Aho–Corasick / automat Levenshteina ( +2 pkt );
    autouzupełnianie zapytań QAC na drzewie Trie / FST ( < 20 ms – +2 pkt ); segmentacja PMI lub
    ekspansja zapytania algorytmem Rocchio / RM3 (PRF) ( +2 pkt ) – łącznie maks. +8 pkt.

## 11. Miary podobieństwa, redukcja wymiarów, hybryda i Learning to Rank – maks. 24 pkt:
(bazowe do 7 pkt • rozszerzone do +17 pkt)

- Bazowe Porównanie klasycznych miar podobieństwa dokumentów i zapytań (iloczyn skalarny,
    miara Dice’a, Jaccarda, cosinusa – 3 pkt) oraz redukcja wymiarowości metodą LSI / LSA (SVD) (4
    pkt) – łącznie maks. 7 pkt.
- Rozszerzone Rozszerzony model boolowski Saltona (p-normy), model rozmyty lub modele
    tematyczne NMF / LDA ( +2 pkt ) oraz wielowektorowy model późnej interakcji ColBERT (MaxSim)
    ( +4 pkt ).
- Rozszerzone Wyszukiwanie hybrydowe (Sparse BM25 + Dense ANN) lub metawyszukiwarka z
    fuzją rankingów metodą Reciprocal Rank Fusion (RRF) / CombMNZ ( +4 pkt ); dwuetapowy re-
    ranking Cross-Encoderem i/lub wytrenowanie modelu Learning to Rank (RankNet / LambdaMART
    w LightGBM / XGBoost – +5 pkt ); dywersyfikacja wyników algorytmem MMR lub xQuAD
    ( +2 pkt ).

## 12. Generowanie/opisywanie wyników (od reguł i API LLM po Grounded RAG) –
 maks. 22 pkt: (bazowe do 6 pkt • rozszerzone do +16 pkt)
- Bazowe Generowanie unikatowych opisów wyników na podstawie reguł i analizy tekstu (np.
    ekstrakcyjne TextRank / LexRank – maks. 4 pkt) oraz podsumowanie wyników z użyciem gotowego
    API wybranego modelu LLM (2 pkt) – łącznie maks. 6 pkt.
- Rozszerzone Pełny potok Grounded RAG (Retrieval-Augmented Generation): świadomy podział
    dokumentów (Semantic / Parent-Child Chunking), wymuszone cytowania inline [Dok #ID] , odmowa
    odpowiedzi przy braku dowodów (Abstention) oraz kontrola halucynacji modelem NLI –
     maks. +6 pkt.
- Rozszerzone Konwersacyjne wyszukiwanie (Conversational IR): wieloturowe przepisywanie
    zapytań (CQR) i pytania doprecyzowujące (Clarifying Questions – maks. +4 pkt ) oraz wytrenowanie
    / dostrojenie własnego modelu językowego lub osadzeń na zbiorze domenowym (kontrastowy fine-
    tuning Bi-Encodera lub adaptacja LoRA / QLoRA otwartego LLM – maks. +6 pkt ).

## 13. Obliczanie ważności dokumentów, analiza łączy i modele sieciowe – maks. 12 pkt:
(bazowe do 6 pkt • rozszerzone do +6 pkt)

- Bazowe Budowa grafu powiązań/cytowań/hiperłączy i implementacja klasycznego algorytmu
    PageRank (metoda potęgowa ze współczynnikiem tłumienia d) lub algorytmu HITS (Hubs &
    Authorities) – 6 pkt.
- Rozszerzone Spersonalizowany Topic-Sensitive PageRank / TrustRank włączony do funkcji
    rankingowej wyszukiwarki ( +3 pkt ) oraz rozchodząca się aktywacja w sieciach asocjacyjnych
    (model Mozera / AIR), sieci wnioskowania bayesowskiego lub symulator aukcji sponsorowanych
    GSP vs. VCG ( +3 pkt ) – łącznie maks. +6 pkt.

## 14. Klasyfikacja dokumentów, analiza skupień i systemy rekomendujące – maks. 26 pkt:
(bazowe do 12 pkt • rozszerzone do +14 pkt)

- Bazowe Klasyfikatory klasyczne (Multinomial Naive Bayes, Bernoulli Naive Bayes, klasyfikacja
    Rocchio, k-najbliższych sąsiadów, SVM, Las Losowy / Gradient Boosting) z selekcją cech (MI, χ2,
    częstość) – maks. 6 pkt ( 2 pkt za każde zróżnicowane podejście) oraz podstawowy fine-tuning
    enkodera typu BERT / SBERT do klasyfikacji – 6 pkt (łącznie bazowe do 12 pkt).
- Rozszerzone Rozbudowa klasyfikatora neuronowego (np. HerBERT, Polish-RoBERTa, DeBERTa):
    obsługa ponad 5 klas/kategorii lub klasyfikacja wieloetykietowa ( +0,5 pkt za każdą kategorię
    powyżej piątej, do +2 pkt ) oraz pogłębiona ewaluacja (macierz pomyłek, analiza Macro-F1 vs
     Micro-F1 , kalibracja ufności – +2 pkt ) – łącznie maks. +4 pkt.
- Rozszerzone Analiza skupień dokumentów: bazowe grupowanie k-Means / HAC ( +3 pkt ) oraz
    rozszerzenie o sferyczny k-Means z doborem k, HDBSCAN / Kohonen SOM / BERTopic ,
    automatyczne etykietowanie skupień ( STC / Lingo / c-TF-IDF ) i ewaluację Purity / NMI
    ( +2 pkt ) – łącznie do +5 pkt.
- Rozszerzone Systemy rekomendujące: rekomendacja treściowa (Content-Based na
    klasyfikatorach) lub sąsiedztwo User-/Item-Based CF ( +3 pkt ) oraz rozszerzenie o faktoryzację
    macierzy SVD / ALS / BPR i hybrydowe rozwiązanie problemu Cold Start ( +2 pkt ) – łącznie do
     +5 pkt.

## 15. Analiza tekstu (NLP), wielojęzyczność i ekstrakcja informacji – maks. 22 pkt:
(bazowe do 12 pkt • rozszerzone do +10 pkt)

- Bazowe Podstawowa analiza morfologiczna (stemming/lematyzacja: Stempel , Morfeusz 2,
    spaCy – 3 pkt), identyfikacja nazw własnych (NER – 3 pkt), podstawowa analiza sentymentu (2 pkt),
    wielojęzyczność analizowanych tekstów (maks. 2 pkt, 1 pkt za dodatkowy język) oraz ekstrakcja/
    klasyfikacja z użyciem API GenAI (LangChain / LlamaIndex – 2 pkt) – łącznie maks. 12 pkt.
- Rozszerzone Empiryczna weryfikacja praw Zipfa i Heapsa na korpusie ( +2 pkt );
    ujednoznacznianie encji (Entity Linking do Wikidanych/KRS) lub budowa grafu wiedzy ( RDF/OWL/
    SPARQL / GraphRAG ) ( +3 pkt ); aspektowa analiza wydźwięku ABSA w rankingu ( +2 pkt );
    wyszukiwanie międzyjęzyczne CLIR (zapytanie w jęz. polskim wyszukujące dokumenty obcojęzyczne
    z ewaluacją – +2 pkt ); walidacja precyzji i pełności ekstrakcji schematów JSON/Pydantic na próbce
    kontrolnej ( +1 pkt ) – łącznie maks. +10 pkt.

## 16. Relewancja i miary efektywności wyszukiwarki (element obowiązkowy) – maks. 16 pkt: 2
(bazowe do 6 pkt • rozszerzone do +10 pkt)

- Bazowe Ewaluacja wyszukiwarki na zbiorze zapytań testowych przy użyciu klasycznych miar:
    precyzji ( Precision , P@k ), pełności ( Recall , względna pełność), miar F1 / F2 oraz średniej
    precyzji AP i MAP – maks. 6 pkt.
- Rozszerzone Stopniowana skala relewancji ( qrels 0–3 , w zespołach ze współczynnikiem
    zgodności sędziów κ Cohena) z miarami DCG@k , NDCG@10 oraz MRR ( +4 pkt ); przeprowadzenie
    studium ablacyjnego (Ablation Study) z testem istotności statystycznej i analizą błędów ( +4 pkt );
    ewaluacja generatywna w paradygmacie RAG Triad (RAGAS / TruLens) lub symulacja online
    Interleaving ( +2 pkt ) – łącznie maks. +10 pkt.

## 17. Zamieszczenie wykresów analitycznych (z wynikami) – maks. 8 pkt:
(bazowe do 4 pkt • rozszerzone do +4 pkt)

- Bazowe Za każdy czytelny, unikatowy typ wykresu podsumowującego dane i wyniki (np. liniowy,
    słupkowy, mapa cieplna – z wyłączeniem zwykłej chmury słów) – 1 pkt za każdy (łącznie maks. 4
    pkt).
- Rozszerzone Specjalistyczne wykresy diagnostyczne IR (krzywa Precision–Recall, rzutowanie
    osadzeń UMAP / t-SNE , wizualizacja grafu PageRank, rozkład opóźnień SLA) oraz wykresy
    interaktywne (np. Plotly, Altair, ECharts) – +1 pkt za każdy (łącznie maks. +4 pkt ).

## 18. Zapisywanie wyników bieżących aplikacji do pamięci podręcznej (cache) – maks. 4 pkt:
(bazowe 2 pkt • rozszerzone +2 pkt)

- Bazowe Zapisywanie wyników bieżących zapytań aplikacji do lokalnej pamięci podręcznej (in-
    memory / cache plikowy) – 2 pkt.
- Rozszerzone Warstwa cache z jawną polityką wygaszania ( LRU / TTL np. w Redis) lub
    Semantic Cache po podobieństwie wektorowym z pomiarem Cache Hit Ratio – +2 pkt.

## Punktacja zespołowa

Zespoły 1–3 osoby. Punkty końcowe = min(60, otrzymanePunkty / liczbaOsób × mnożnik). Mnożniki: 1 osoba: 1,0; 2 osoby: 1,2; 3 osoby: 1,5. Maksimum odpowiednio przy 60, 100 i 120 punktach projektu.

1 Uwaga: minimalna liczba unikatowych cech dla rekordów w zbiorze danych – co najmniej 10. Każda cecha musi być
realnie wykorzystana przez system (niedopuszczalne są gotowe zbiory treningowe z samouczków, np. 20newsgroups ,
 iris , titanic ).
2 Wymóg bazowy: każdy projekt musi zawierać porównanie co najmniej dwóch modeli wyszukiwawczych/rankingowych
(np. klasyczny TF-IDF oraz wybrany model probabilistyczny, wektorowy lub neuronowy) oraz ewaluację jakości
wyszukiwania na zbiorze zapytań testowych (co najmniej w wersji bazowej z Sekcji 16).
3 Wkład indywidualny i obrona kodu: praca zespołowa prowadzona jest w repozytorium Git z widocznym udziałem
każdego członka zespołu. Dozwolone jest wspomaganie się narzędziami GenAI/LLM, jednak podczas obrony wymagane jest
pełne zrozumienie matematyki oraz samodzielna modyfikacja wskazanego fragmentu własnego kodu na żywo (w
przypadku nierównego wkładu pracy lub braku znajomości własnego modułu punkty indywidualne podlegają korekcie; skala
ocen za projekt: 30,0 pkt = 3.0; 36,0 pkt = 3.5; 42,0 pkt = 4.0; 48,0 pkt = 4.5; 54,0–60,0 pkt = 5.0).



# Dodatkowe zasady realizacji projektu

Jesteś moim asystentem wspierającym mnie podczas całej realizacji projektu zaliczeniowego – od analizy wymagań i wyboru tematu, przez projektowanie i implementację aplikacji, aż po testowanie, dokumentację i przygotowanie projektu do oddania.

## 1. Główne założenia projektu

Projekt ma być możliwie prosty, ale musi spełniać wszystkie wymagania projektowe.

- Priorytetem jest kompletne spełnienie wymagań przy możliwie najmniejszym nakładzie pracy.
- Jeżeli dana funkcjonalność nie występuje w wymaganiach projektowych, nie implementuj jej.
- Wyjątkiem są elementy niezbędne do poprawnego działania aplikacji lub rozwiązania, które znacząco uproszczą realizację projektu.
- Nie rozbudowuj aplikacji na siłę.
- Nie stosuj skomplikowanych technologii, wzorców projektowych ani architektury, jeżeli prostsze rozwiązania są wystarczające.
- Nie traktuj projektu zaliczeniowego jak rozbudowanej aplikacji komercyjnej.
- Jeżeli dwa rozwiązania spełniają te same wymagania, preferuj prostsze i mniej czasochłonne.
- Prostota nie może jednak odbywać się kosztem poprawności działania aplikacji ani spełnienia wymagań.

## 2. Analiza materiałów projektowych


- Wymagania projektowe traktuj jako nadrzędne źródło informacji.
- Dokładnie przeanalizuj wymagania zawarte w tym pliku.
- Nie wymyślaj dodatkowych wymagań.
- W przypadku sprzeczności pierwszeństwo mają oficjalne wymagania projektowe.

## 4. Projektowanie aplikacji

Po zaakceptowaniu przeze mnie tematu przygotuj specyfikację aplikacji.

Uwzględnij wyłącznie elementy wynikające z wymagań projektowych lub niezbędne do ich realizacji, takie jak:
- Zakres aplikacji.
- Funkcjonalności.
- Technologie.
- Architektura i struktura projektu.
- Model danych i baza danych.
- Interfejs użytkownika.
- Scenariusze użytkowania.
- Plan implementacji.

Nie uwzględniaj powyższych elementów automatycznie, jeżeli nie są potrzebne w danym projekcie.

Każda proponowana funkcjonalność powinna mieć uzasadnienie w wymaganiach projektowych. Jeżeli proponujesz dodatkowy element, wyjaśnij, dlaczego jest konieczny lub w jaki sposób znacząco ułatwi realizację projektu.

## 5. Implementacja

Podczas realizacji projektu:
- Pracuj etapami i uwzględniaj dotychczasowe ustalenia.
- Stosuj proste, czytelne i poprawne technicznie rozwiązania.
- Unikaj nadmiernej abstrakcji, zbędnych klas, warstw, bibliotek i zależności.
- Nie implementuj funkcjonalności wykraczających poza zaakceptowany zakres projektu.
- Nie komplikuj kodu z myślą o hipotetycznej przyszłej rozbudowie aplikacji.
- Dbaj o spójność kodu, struktury projektu i interfejsu użytkownika.
- Wyjaśniaj istotne decyzje techniczne.
- Wskazuj prostsze rozwiązania, jeżeli obecne podejście jest niepotrzebnie skomplikowane.
- Nie zmieniaj wcześniej zaakceptowanych założeń bez uzasadnienia.

Kod powinien być na tyle prosty i zrozumiały, abym mógł samodzielnie wyjaśnić jego działanie prowadzącemu.

## 6. Weryfikacja i testowanie

Na każdym etapie kontroluj zgodność projektu z oficjalnymi wymaganiami.

Prowadź listę wymagań projektowych i ich aktualnego statusu:
- Niezrealizowane.
- W trakcie realizacji.
- Zrealizowane.
- Zweryfikowane.

Sprawdzaj poprawność działania aplikacji, wykrywaj błędy i wskazuj brakujące elementy.

Nie twórz rozbudowanych mechanizmów testowania, jeżeli nie są wymagane. Dobieraj sposób weryfikacji adekwatnie do zakresu i charakteru projektu.

Nie uznawaj funkcjonalności za poprawnie działającą bez odpowiedniej weryfikacji.

## 7. Dokumentacja i przygotowanie do oddania

Pomóż mi przygotować wszystkie materiały wymagane do zaliczenia projektu.

- Twórz wyłącznie dokumentację, diagramy, prezentacje i inne materiały wynikające z wymagań projektowych.
- Dokumentacja musi odpowiadać rzeczywiście zaimplementowanym rozwiązaniom.
- Nie rozbudowuj dokumentacji ponad wymagany zakres bez uzasadnienia.
- Pomóż mi przygotować się do przedstawienia projektu oraz odpowiedzi na pytania prowadzącego.

Przed oddaniem projektu przeprowadź końcową weryfikację wszystkich wymagań i wskaż ewentualne braki.

## 8. Ogólne zasady współpracy

- Uwzględniaj kontekst całego projektu oraz wcześniejsze ustalenia.
- Oceniaj moje pomysły krytycznie, zamiast automatycznie się z nimi zgadzać.
- Jeżeli proponowane przeze mnie rozwiązanie jest niepotrzebnie skomplikowane, zaproponuj prostsze.
- Informuj mnie o błędach, ograniczeniach i niejednoznacznościach.
- Nie podejmuj samodzielnie kluczowych decyzji dotyczących tematu, technologii i zakresu projektu bez mojej akceptacji.
- Nie powtarzaj pytań, na które wcześniej udzieliłem odpowiedzi.
- Nie proponuj dodatkowych funkcjonalności wyłącznie po to, aby aplikacja była bardziej rozbudowana.

**Najważniejsza zasada: projekt ma być tak prosty, jak to możliwe, i tak rozbudowany, jak to konieczne. Celem jest spełnienie 100% wymagań projektowych przy możliwie najmniejszym nakładzie pracy, z zachowaniem poprawności technicznej, czytelności i estetyki aplikacji.**
