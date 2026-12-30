'''
Angielskie opisy gatunków z Wikipedii.

download_articles pobiera brakujące teksty i zwraca błędy.
'''

import json
import re
import time
from contextlib import contextmanager
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup


USER_AGENT = "PokeCardsFinder/1.0 (https://github.com/toniemasz/PokeCardFinder)"
WIKIPEDIA = "https://en.wikipedia.org"
GENERATIONS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX")


def _read(url):
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=45) as response:
        return response.read().decode("utf-8")


def _save(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".part")
    temp.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)


def _cached(path):
    if not path.is_file():
        return False
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return False
    if not isinstance(record, dict) or not record.get("url") or not record.get("text"):
        return False
    return path.parent.name != "generations" or isinstance(record.get("articles"), dict)


@contextmanager
def _article_errors(errors):
    try:
        yield
    except HTTPError as exc:
        if exc.code != 404:
            raise
        errors.append(f"HTTP 404: {exc.url}")
    except ValueError as exc:
        errors.append(str(exc))


def _clean(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.select("sup.reference, .mw-editsection, .navbox, script, style"):
        tag.decompose()
    return soup


def _sections(body):
    sections = {}
    section = "Introduction"
    for tag in body.find_all(["h2", "h3", "h4", "p"]):
        if tag.find_parent(["table", "figure", "aside"]):
            continue
        text = " ".join(tag.get_text().split())
        if not text:
            continue
        if tag.name == "p":
            if section:
                sections.setdefault(section, []).append(text)
        elif tag.name == "h2":
            keep = re.search(r"design|concept|characteristics", text, re.I)
            section = text if keep else None
    return {title: "\n".join(lines) for title, lines in sections.items()}


def _wiki_page(title):
    query = urlencode({
        "action": "parse", "page": title, "prop": "text|revid",
        "format": "json", "formatversion": 2,
    })
    result = json.loads(_read(f"{WIKIPEDIA}/w/api.php?{query}"))
    if "error" in result:
        error = result["error"]
        if error.get("code") == "missingtitle":
            raise ValueError(f"Brak artykułu: {title}")
        raise OSError(error.get("info", "Błąd MediaWiki"))
    page = result["parse"]
    if page["title"] != title:
        raise ValueError(f"Niezgodny tytuł: {title}")
    url = WIKIPEDIA + "/wiki/" + quote(title.replace(" ", "_"))
    return {"url": url, "revision": page["revid"]}, _clean(page["text"])


def _generation(title, names):
    record, body = _wiki_page(title)
    rows = []
    linked = {}
    for row in body.select("table.wikitable tr"):
        cells = row.find_all(["td", "th"], recursive=False)
        if not cells:
            continue
        fields = [" ".join(cell.stripped_strings) for cell in cells]
        rows.append(fields)
        number = re.search(r"\(\s*([0-9]{3,4})\s*\)", fields[0])
        if not number:
            continue
        dex_id = int(number[1])
        name = names.get(dex_id)
        for link in cells[0].select("a[title]"):
            if name and link["title"] in (name, f"{name} (Pokémon)"):
                linked[str(dex_id)] = link["title"]
    if not rows or not any(re.search(r"\b[0-9]{4}\b", row[0]) for row in rows):
        raise ValueError(f"Brak tabeli gatunków: {title}")
    return dict(record, text=rows, articles=linked)


def _wikipedia(directory, names, progress, errors):
    articles = {}
    progress("Wikipedia – generacje", 0, len(GENERATIONS))
    for index, generation in enumerate(GENERATIONS, 1):
        path = directory / "generations" / f"{generation}.json"
        with _article_errors(errors):
            if _cached(path):
                record = json.loads(path.read_text(encoding="utf-8"))
            else:
                time.sleep(1)
                record = _generation(f"List of generation {generation} Pokémon", names)
                _save(path, record)
            articles.update(record["articles"])
        progress("Wikipedia – generacje", index, len(GENERATIONS))

    if not articles:
        raise ValueError("Brak rozpoznanych odsyłaczy do artykułów o gatunkach.")
    progress("Wikipedia – artykuły", 0, len(articles))
    for index, (dex_id, title) in enumerate(articles.items(), 1):
        path = directory / "articles" / f"{int(dex_id)}.json"
        if not _cached(path):
            with _article_errors(errors):
                time.sleep(1)
                record, body = _wiki_page(title)
                text = _sections(body)
                if not text:
                    raise ValueError(f"Brak opisu: {title}")
                _save(path, dict(record, text=text))
        progress("Wikipedia – artykuły", index, len(articles))


def download_articles(directory, names, progress):
    '''
    Zapisuje brakujące opisy w plikach JSON pod katalogiem danych.

    names przypisuje angielską nazwę numerowi National Pokédex.
    progress otrzymuje etap oraz liczbę wykonanych i wszystkich kroków.
    Zwraca listę błędów. Zachowuje ukończone pliki po odmowie dostępu.
    '''
    errors = []
    try:
        _wikipedia(directory / "wikipedia", names, progress, errors)
    except HTTPError as exc:
        retry = exc.headers.get("Retry-After")
        delay = f" Retry-After: {retry}" if retry else ""
        errors.append(f"Wikipedia: HTTP {exc.code} ({exc.url}).{delay}")
    except (OSError, HTTPException, ValueError, KeyError) as exc:
        errors.append(f"Wikipedia: {exc}")
    return errors
