'''
Przygotowanie katalogu Pokémon TCG z danymi PokéAPI i TCGdex.

load_pokemon_tcg_cards i load_pokemon_tcg_sets odczytują lokalne dane.
download_texts uzupełnia pliki kart, PokéAPI i opisy z Wikipedii.
match_cards przypisuje kartom jednoznaczne identyfikatory TCGdex.
load_catalog łączy trzy źródła na potrzeby importu.
variants i prices wydzielają warianty i ceny z danych rynkowych.
'''

import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from threading import local
from urllib.error import HTTPError
from urllib.parse import quote, unquote
from urllib.request import urlopen, urlretrieve
from zipfile import ZipFile

import pandas as pd

from cards.services.articles import download_articles


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
TCGDEX_DIR = DATA_DIR / "tcgdex"
_connections = local()

POKEMON_TCG_URL = (
    "https://github.com/PokemonTCG/"
    "pokemon-tcg-data/archive/refs/heads/master.zip"
)
POKEMON_TCG_RAW = "https://raw.githubusercontent.com/PokemonTCG/pokemon-tcg-data/master"

POKEAPI_URL = (
    "https://raw.githubusercontent.com/"
    "PokeAPI/pokeapi/master/data/v2/csv/"
)

POKEAPI_FILES = [
    "pokemon_species.csv",
    "pokemon_species_names.csv",
    "pokemon_species_flavor_text.csv",
    "pokemon_color_names.csv",
    "pokemon_habitat_names.csv",
    "languages.csv",
]


def _download_pokemon_tcg():
    cards_dir = DATA_DIR / "pokemon_tcg" / "cards" / "en"
    sets_path = DATA_DIR / "pokemon_tcg" / "sets" / "en.json"

    if any(cards_dir.glob("*.json")):
        if not sets_path.is_file() or not sets_path.stat().st_size:
            with urlopen(f"{POKEMON_TCG_RAW}/sets/en.json", timeout=45) as response:
                sets = json.load(response)
            if not sets or not all(item.get("id") for item in sets):
                raise ValueError("Brak listy zestawów Pokémon TCG.")
            sets_path.parent.mkdir(parents=True, exist_ok=True)
            _save_json(sets_path, sets)
        for item in load_pokemon_tcg_sets():
            set_id = item["id"]
            if not set_id.isalnum():
                raise ValueError(f"Niepoprawne ID zestawu: {set_id}")
            path = cards_dir / f"{set_id}.json"
            if path.exists() and path.stat().st_size:
                continue
            url = f"{POKEMON_TCG_RAW}/cards/en/{set_id}.json"
            with urlopen(url, timeout=45) as response:
                cards = json.load(response)
            if not cards or not all(
                card["id"].rsplit("-", 1)[0] == set_id for card in cards
            ):
                raise ValueError(f"Niezgodny zestaw kart: {set_id}")
            _save_json(path, cards)
        return
    DATA_DIR.mkdir(exist_ok=True)

    archive_path = DATA_DIR / "pokemon_tcg.zip"

    urlretrieve(POKEMON_TCG_URL, archive_path)

    with ZipFile(archive_path) as archive:
        for file in archive.namelist():
            parts = file.split("/", 1)

            if len(parts) != 2:
                continue

            relative_path = parts[1]

            if (
                relative_path.startswith("cards/en/")
                or relative_path == "sets/en.json"
            ) and relative_path.endswith(".json"):
                target = DATA_DIR / "pokemon_tcg" / relative_path
                if target.is_file() and target.stat().st_size:
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                _save_json(target, json.loads(archive.read(file)))

    archive_path.unlink()


def load_pokemon_tcg_cards():
    '''
    Łączy lokalne listy kart w kolejności nazw plików.

    Bez plików zwraca pustą listę.
    '''
    cards_dir = DATA_DIR / "pokemon_tcg" / "cards" / "en"

    cards = []

    for path in sorted(cards_dir.glob("*.json")):
        with path.open(encoding="utf-8") as file:
            cards.extend(json.load(file))

    return cards


def load_pokemon_tcg_sets():
    '''
    Zwraca listę angielskich zestawów z lokalnego pliku JSON.

    Zgłasza FileNotFoundError, jeśli plik nie został jeszcze pobrany.
    '''
    path = DATA_DIR / "pokemon_tcg" / "sets" / "en.json"

    with path.open(encoding="utf-8") as file:
        return json.load(file)


def _download_pokeapi(files=POKEAPI_FILES):
    directory = DATA_DIR / "pokeapi"
    directory.mkdir(parents=True, exist_ok=True)

    for filename in files:
        path = directory / filename

        if path.is_file() and path.stat().st_size:
            continue

        with urlopen(POKEAPI_URL + filename, timeout=45) as response:
            data = response.read()
        header, _, rows = data.partition(b"\n")
        if b"," not in header or not rows.strip() or b"<" in header:
            raise ValueError(f"Niepoprawny CSV PokéAPI: {filename}")
        temp = path.with_suffix(".part")
        temp.write_bytes(data)
        temp.replace(path)


def _tcgdex(endpoint):
    for attempt in range(4):
        if not hasattr(_connections, "http"):
            _connections.http = HTTPSConnection("api.tcgdex.net", timeout=45)
        http = _connections.http
        try:
            http.request("GET", "/v2/en/" + endpoint)
            response = http.getresponse()
            body = response.read()
            if response.status == 200:
                return json.loads(body)
            if response.status != 429 and response.status < 500:
                raise ValueError(f"{endpoint}: HTTP {response.status}")
            delay = int(response.getheader("Retry-After") or 2 ** attempt)
        except (OSError, HTTPException, json.JSONDecodeError):
            http.close()
            delay = 2 ** attempt
        time.sleep(delay)
    raise OSError(f"TCGdex: {endpoint}")


def _save_json(path, records):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)


def _load_tcgdex():
    TCGDEX_DIR.mkdir(parents=True, exist_ok=True)
    records = []
    for endpoint in ("cards", "sets"):
        path = TCGDEX_DIR / f"{endpoint}.json"
        if not path.exists():
            _save_json(path, _tcgdex(endpoint))
        records.append(json.loads(path.read_text(encoding="utf-8")))
    return records


def _card_detail(card_id):
    detail = _tcgdex("cards/" + quote(card_id, safe="!"))
    if detail["id"] != card_id:
        raise ValueError(f"TCGdex: {card_id} != {detail['id']}")
    return detail


def _download_details(cards, ids, progress, label):
    pending = [
        i for i, card in enumerate(cards)
        if card["id"] in ids and "category" not in card
    ]
    if not pending:
        return
    progress(label, 0, len(pending))
    with ThreadPoolExecutor(max_workers=6) as pool:
        for start in range(0, len(pending), 1000):
            batch = pending[start:start + 1000]
            results = pool.map(_card_detail, (cards[i]["id"] for i in batch))
            try:
                for count, (index, detail) in enumerate(zip(batch, results), start + 1):
                    cards[index] = detail
                    if count % 10 == 0 and count < len(pending):
                        progress(label, count, len(pending))
            finally:
                _save_json(TCGDEX_DIR / "cards.json", cards)
    progress(label, len(pending), len(pending))


def _title(names):
    names = names.str.replace(r"^Basic (.+ Energy)$", r"\1", regex=True)
    names = names.str.replace(
        r"^(Professor's Research|Boss's Orders|Thought Wave Machine) \(.+\)$",
        r"\1", regex=True,
    )
    names = names.replace("Impostor Professor Oak", "Imposter Professor Oak")
    names = names.str.replace(r" (LV\.X|δ)$", "", regex=True)
    names = names.str.replace(r" (★|☆|Star)$", " Star", regex=True)
    return (
        names.str.normalize("NFC").str.casefold()
        .str.replace("’", "'", regex=False)
        .str.replace(r"_+", "_", regex=True)
        .str.replace(r"[\s\[\]()—-]", "", regex=True)
    )


def _set_key(names):
    return names.str.casefold().str.replace(r"[^\w]", "", regex=True)


def _map_sets(sets, dex_sets):
    labels = dex_sets.set_index("name").id
    ids = sets.name.map(labels).fillna(sets.id.where(sets.id.isin(dex_sets.id)))
    normalized = dex_sets.set_index(_set_key(dex_sets.name)).id
    ids = ids.fillna(_set_key(sets.name).map(normalized))
    ids = ids.fillna(sets.id.map({"fut20": "fut2020", "me55c": "30th-c"}))
    return dict(zip(sets.id, ids))


def _number(numbers):
    return numbers.str.replace(r"^([A-Za-z]*)0+(?=\d+$)", r"\1", regex=True)


def _authors(names):
    return names.str.split(r"\s*[+,]\s*").map(sorted).str.join(" + ")


def match_cards(cards, sets, dex, dex_sets):
    '''
    Zwraca serię ID TCGdex indeksowaną przez ID kart Pokémon TCG.

    Porównuje zestaw, numer i tytuł. Dla przedruków Classic zamiast numeru
    porównuje ilustratorów. Pomija wszystkie pary, w których którekolwiek ID
    występuje więcej niż raz.
    '''
    left = cards[["id", "set_id", "name", "number", "artist"]].copy()
    left["dex_set"] = left.set_id.map(_map_sets(sets, dex_sets))
    unown = left.set_id.eq("ex10") & left.name.eq("Unown")
    left.loc[unown, "dex_set"] = "exu"
    left["title"] = _title(left.name)
    left["num"] = _number(left.number)

    right = pd.DataFrame(dex, columns=["id", "name", "localId", "illustrator"])
    right = right.rename(columns={"id": "tcgdex_id"})
    right["dex_set"] = right.tcgdex_id.str.rsplit("-", n=1).str[0]
    right["title"] = _title(right.name)
    right["num"] = _number(right.localId.map(unquote))

    classic = left.set_id.isin(["cel25c", "me55c"])
    normal = left[~classic].merge(right, on=["dex_set", "num", "title"])
    reprints = left[classic].dropna(subset=["artist"]).copy()
    candidates = right[right.dex_set.isin(reprints.dex_set)].dropna(
        subset=["illustrator"]
    ).copy()
    reprints["authors"] = _authors(reprints.artist)
    candidates["authors"] = _authors(candidates.illustrator)
    prints = reprints.merge(candidates, on=["dex_set", "authors", "title"])
    pairs = pd.concat([normal, prints], ignore_index=True)
    ambiguous = pairs.id.duplicated(False) | pairs.tcgdex_id.duplicated(False)
    return pairs.loc[~ambiguous].set_index("id").tcgdex_id


def _prepare_species():
    def _read(name):
        return pd.read_csv(DATA_DIR / "pokeapi" / f"{name}.csv")

    languages = _read("languages")
    en = languages.loc[languages.identifier.eq("en"), "id"].item()

    def _english_names(kind):
        names = _read(f"pokemon_{kind}_names")
        return names[names.local_language_id.eq(en)].set_index(f"pokemon_{kind}_id")

    species = _read("pokemon_species").set_index("id")
    names = _english_names("species")
    species["name"] = names.name
    species["genus"] = names.genus
    species["color"] = species.color_id.map(_english_names("color").name)
    species["habitat"] = species.habitat_id.map(_english_names("habitat").name)
    species = species.rename(columns={"generation_id": "generation"})
    species = species[[
        "identifier", "name", "genus", "color", "habitat", "generation",
        "is_legendary", "is_mythical",
    ]].reset_index()

    texts = _read("pokemon_species_flavor_text")
    texts = texts[texts.language_id.eq(en)].copy()
    texts["description"] = texts.flavor_text.str.replace(r"\s+", " ", regex=True).str.strip()
    descriptions = texts.groupby(["species_id", "description"], as_index=False).agg(
        version_ids=("version_id", list)
    )
    return species, descriptions


def _words(names):
    return (
        names.str.casefold().str.replace("’", "'", regex=False)
        .str.replace(r"\s+([♂♀])", r"\1", regex=True)
        .str.replace(r"[-\[\]]", " ", regex=True)
    )


def _species_links(cards, species, details):
    names = species.set_index("id").name

    def _confirmed(rows, numbers):
        pairs = rows[["id", "name"]].assign(species_id=numbers)
        pairs = pairs.explode("species_id").dropna(subset=["species_id"])
        pairs = pairs[pairs.species_id.isin(names.index)]
        titles = _words(pairs.name)
        labels = _words(pairs.species_id.map(names))
        ok = [f" {label} " in f" {title} " for title, label in zip(titles, labels)]
        return pairs.loc[ok, ["id", "species_id"]]

    pokemon = cards[cards.category.eq("Pokémon")]
    numbers = pokemon.nationalPokedexNumbers
    links = _confirmed(pokemon, numbers)
    count = numbers.str.len()
    incomplete = pokemon.name.str.contains(" & ") & count.lt(
        count.groupby(pokemon.name).transform("max")
    )
    check = pokemon[incomplete | ~pokemon.id.isin(links.id)]
    extra = check.tcgdex_id.map(details.dexId)
    legend = check.id.isin(["me55c-99", "me55c-100"])
    if legend.any():
        halves = details.dexId.reindex(["30th-c-019", "30th-c-020"]).dropna()
        if len(halves) == 2:
            common = sorted(set.intersection(*halves.map(set)))
            extra.loc[legend] = check.loc[legend, "id"].map(lambda _: common)
    pairs = pd.concat([links, _confirmed(check, extra)]).drop_duplicates()
    return pairs.rename(columns={"id": "card_id"}).astype({"species_id": int})


def _prepare_sets():
    sets = pd.json_normalize(load_pokemon_tcg_sets()).rename(columns={
        "releaseDate": "release_date", "printedTotal": "printed_total",
        "ptcgoCode": "ptcgo_code", "images.logo": "logo", "images.symbol": "symbol",
    })
    sets["release_date"] = pd.to_datetime(sets.release_date, format="%Y/%m/%d").dt.date
    sets["printed_total"] = sets.printed_total.astype("Int64")
    return sets[[
        "id", "name", "series", "release_date", "printed_total",
        "total", "ptcgo_code", "logo", "symbol",
    ]]


def _prepare_cards():
    cards = pd.json_normalize(load_pokemon_tcg_cards()).rename(columns={
        "supertype": "category", "flavorText": "flavor_text",
        "images.small": "image_small", "images.large": "image_large",
    })
    cards["set_id"] = cards.id.str.rsplit("-", n=1).str[0]
    fossil = cards.id.eq("zsv10pt5-80") & cards.number.eq("60")
    cards.loc[fossil, "number"] = "80"
    cards["rarity"] = cards.rarity.str.replace(
        r"^Holo Rare (V|VMAX|VSTAR)$", r"Rare Holo \1", regex=True
    ).replace("MEGA_ATTACK_RARE", "Mega Attack Rare")
    subtypes = cards.subtypes.explode().replace("LEVEL-UP", "Level-Up")
    cards["subtypes"] = subtypes.dropna().groupby(level=0).agg(list)
    return cards[[
        "id", "set_id", "name", "number", "category", "types", "subtypes",
        "artist", "rarity", "flavor_text", "image_small", "image_large",
        "nationalPokedexNumbers",
    ]].copy()


def _ignore_progress(label, done, total):
    pass


def download_texts(*, progress=_ignore_progress):
    '''
    Uzupełnia pliki tekstowe bez zapisu do SQLite.

    Zwraca listę błędów dodatkowych źródeł. Przerwanie pobierania nie
    usuwa ukończonych plików. Funkcja progress otrzymuje etap i liczniki.
    '''
    _download_pokemon_tcg()
    _download_pokeapi()
    extra = (
        "pokemon.csv", "pokemon_types.csv", "types.csv", "pokemon_shapes.csv",
        "pokemon_shape_prose.csv", "pokemon_forms.csv", "pokemon_evolution.csv",
        "pokemon_abilities.csv", "abilities.csv", "ability_prose.csv",
    )
    errors = []
    for filename in extra:
        try:
            _download_pokeapi([filename])
        except (OSError, HTTPException, ValueError) as exc:
            errors.append(f"{filename}: {exc}")
            if isinstance(exc, HTTPError) and exc.code in (403, 429):
                break

    species, _ = _prepare_species()
    names = species.set_index("id").name.to_dict()
    errors.extend(download_articles(DATA_DIR, names, progress))
    return errors


def load_catalog(*, progress=_ignore_progress):
    '''
    Zwraca dane z trzech źródeł w kolejności wymaganej przez save_catalog().

    Wynik zawiera pięć ramek danych (zestawy, karty, gatunki, opisy i
    powiązania) oraz słownik market z wpisami TCGdex według ID kart Pokémon
    TCG. Karty bez jednoznacznego dopasowania pozostają w katalogu, ale nie
    trafiają do market.

    Może pobrać brakujące pliki. Nie zapisuje danych w bazie.
    Opcjonalna funkcja progress otrzymuje nazwę etapu, licznik i łączną
    liczbę kroków lub kart.
    '''

    #pobierania danych
    progress("Źródła", 0, 3)
    _download_pokemon_tcg()
    progress("Źródła", 1, 3)
    _download_pokeapi()
    progress("Źródła", 2, 3)
    dex, dex_sets = _load_tcgdex()
    progress("Źródła", 3, 3)

    #przygotowanie danych
    progress("Przygotowanie danych", 0, 3)
    sets = _prepare_sets()
    progress("Przygotowanie danych", 1, 3)
    cards = _prepare_cards()
    progress("Przygotowanie danych", 2, 3)
    species, descriptions = _prepare_species()
    progress("Przygotowanie danych", 3, 3)

    #dopasowanie innych numeracji (przedruki)
    classic = {
        c["id"] for c in dex
        if c["id"].startswith(("cel25cc-", "30th-c-"))
    }
    _download_details(dex, classic, progress, "Przedruki TCGdex")

    progress("Dopasowanie kart", 0, 1)
    mapping = match_cards(cards, sets, dex, pd.DataFrame(dex_sets))

    #dodanie identyfikatora TCGdex
    cards["tcgdex_id"] = cards.id.map(mapping)
    progress("Dopasowanie kart", 1, 1)
    _download_details(dex, set(mapping), progress, "Karty TCGdex")

    progress("Łączenie danych", 0, 2)
    details = pd.DataFrame(
        dex, columns=["id", "illustrator", "category", "dexId"]
    ).set_index("id")

    #uzupełnienie brakujących ilustratorów
    cards["artist"] = cards.artist.fillna(cards.tcgdex_id.map(details.illustrator))

    #czyszczenie tekstu
    for field in ("artist", "flavor_text"):
        cleaned = cards[field].str.replace(r"\s+", " ", regex=True).str.strip()
        cards[field] = cleaned.replace("", pd.NA)


    jigglypuff = cards.id.eq("me55c-69") & cards.tcgdex_id.map(
        details.category
    ).eq("Pokemon")

    cards.loc[jigglypuff, "category"] = "Pokémon"
    progress("Łączenie danych", 1, 2)
    links = _species_links(cards, species, details)
    cards = cards.drop(columns="nationalPokedexNumbers")
    by_id = {c["id"]: c for c in dex}

    market = {card_id: by_id[dex_id] for card_id, dex_id in mapping.items()}
    progress("Łączenie danych", 2, 2)
    return sets, cards, species, descriptions, links, market


def variants(card):
    '''
    Generuje pary pól wariantu i jego danych cenowych.

    Ten sam variantId może oznaczać różne wykończenia. Kolejność stempli nie
    ma znaczenia. Dla duplikatów zachowuje ceny pierwszego wpisu.
    '''
    seen = set()
    for item in card.get("variants_detailed") or []:
        fields = {
            "tcgdex_variant_id": item.get("variantId"),
            "type": item.get("type"),
            "subtype": item.get("subtype"),
            "size": item.get("size"),
            "foil": item.get("foil"),
            "stamp": sorted(item["stamp"]) if item.get("stamp") else None,
            "third_party": item.get("thirdParty"),
        }
        key = json.dumps(fields, sort_keys=True)
        if key not in seen:
            seen.add(key)
            yield fields, item.get("pricing")


def prices(pricing):
    '''
    Generuje słowniki pól CardPrice dla każdej dostępnej miary ceny.

    Zachowuje walutę, rynek i wykończenie. Kwoty zwraca jako Decimal. Pomija
    brakujące wartości, zachowując zera.
    '''
    for platform, data in (pricing or {}).items():
        if not data:
            continue
        updated = data.get("updated")
        common = {
            "platform": platform,
            "currency": data["unit"],
            "updated_at": datetime.fromisoformat(updated) if updated else None,
        }
        if platform == "cardmarket":
            for metric, value in data.items():
                if metric in ("unit", "updated", "idProduct") or value is None:
                    continue
                yield dict(
                    common, product_id=data.get("idProduct"),
                    finish="holo" if metric.endswith("-holo") else None,
                    price_type=metric, amount=Decimal(str(value)),
                )
        elif platform == "tcgplayer":
            for finish, group in data.items():
                if not isinstance(group, dict):
                    continue
                for metric, value in group.items():
                    if metric.endswith("Price") and value is not None:
                        yield dict(
                            common, product_id=group.get("productId"), finish=finish,
                            price_type=metric, amount=Decimal(str(value)),
                        )
