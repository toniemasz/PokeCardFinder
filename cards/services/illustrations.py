'''
Opisy ilustracji kart generowane lokalnie przez Qwen3.5-4B MLX 4-bit.

description_path wskazuje wspólny plik karty dla notebooka i komendy.
scan_card pobiera skan przypisany do ID i oblicza jego skrót.
caption_card odczytuje zgodny opis lub generuje go i zapisuje atomowo.
'''

import hashlib
import json
import time
from contextlib import contextmanager
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Event, Thread
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen


MODEL_ID = "mlx-community/Qwen3.5-4B-MLX-4bit"
OUTPUT_DIR = Path("data/card_descriptions/qwen35-4b-mlx-4bit")
PROMPT = """Describe only the visible artwork of this trading card in English.
For framed cards, inspect only the illustration inside the art window.
For full-art cards, inspect the scene behind the text. Ignore the card border,
text, numbers, symbols, UI, foil glare and energy type colors outside the art.
Do not infer facts from the title, printed text, species knowledge or game rules.
Write four short lines using these labels:
Subject: main visible character or object, its colors and pose.
Background: dominant background colors and visible setting, separate from subject.
Details: visible actions, other characters and objects.
Uncertain: anything obscured or ambiguous, or none.
If the artwork is abstract, describe its shapes. Never invent scenery.
Use 'unclear' when you cannot see a detail. No preamble."""


def _weight_status():
    from huggingface_hub.constants import HF_HUB_CACHE

    blobs = Path(HF_HUB_CACHE) / ("models--" + MODEL_ID.replace("/", "--")) / "blobs"
    total = 0
    for path in blobs.glob("*"):
        try:
            size = path.stat()
        except FileNotFoundError:
            continue
        if size.st_size > 1_000_000 or path.name.endswith(".incomplete"):
            total += min(size.st_size, getattr(size, "st_blocks", size.st_size) * 512)
    return f" · pliki modelu na dysku ~{total / 1e9:.2f} GB"


@contextmanager
def _stage(label, weights=False):
    started = time.monotonic()
    stop = Event()

    def _report():
        while not stop.is_set():
            elapsed = int(time.monotonic() - started)
            extra = _weight_status() if weights else ""
            print(f"\r  {label} · {elapsed // 60:02d}:{elapsed % 60:02d}{extra}", end="", flush=True)
            stop.wait(3)

    worker = Thread(target=_report, daemon=True)
    worker.start()
    try:
        yield
    finally:
        stop.set()
        worker.join()
        seconds = time.monotonic() - started
        extra = _weight_status() if weights else ""
        print(f"\r  {label} · {seconds:.1f} s{extra}    ", flush=True)


@lru_cache(maxsize=1)
def _load_model():
    from mlx_vlm import load

    with _stage("Ładowanie Qwen3.5-4B MLX 4-bit", weights=True):
        return load(MODEL_ID)


def _describe(image):
    from mlx_vlm import generate
    from mlx_vlm.prompt_utils import apply_chat_template

    model, processor = _load_model()
    query = apply_chat_template(
        processor, model.config, PROMPT, num_images=1, enable_thinking=False
    )
    with _stage("Generowanie opisu"):
        result = generate(
            model, processor, query, image=[image], temperature=0.0,
            max_tokens=200, enable_thinking=False, verbose=False,
        )
    return result.text.strip()


def scan_card(card):
    '''
    Pobiera duży skan z adresu katalogowego i zwraca obraz RGB oraz SHA-256.

    Odrzuca nieznane hosty, niepasujące ID Scrydex i zbyt małe obrazy.
    '''
    from PIL import Image

    url = card.image_large
    address = urlparse(url)
    if address.scheme != "https" or address.hostname not in {
        "images.pokemontcg.io", "images.scrydex.com",
    }:
        raise ValueError(f"Nieznane źródło obrazu {url}")
    if address.hostname == "images.scrydex.com":
        if address.path != f"/pokemon/{card.id}/large":
            raise ValueError(f"Niezgodny identyfikator obrazu {url}")
    elif not address.path.startswith(f"/{card.id.split('-', 1)[0]}/"):
        raise ValueError(f"Niezgodny zestaw {url}")

    request = Request(url, headers={"User-Agent": "PokeCardsFinder/1.0"})
    with _stage("Pobieranie skanu"), urlopen(request, timeout=30) as response:
        raw = response.read()
    with Image.open(BytesIO(raw)) as original:
        if original.width < 300 or original.height < 400:
            raise ValueError(f"Za mały skan {original.size}")
        image = original.convert("RGB")
    image.thumbnail((768, 1088), Image.Resampling.LANCZOS)
    return image, hashlib.sha256(raw).hexdigest()


def description_path(card_id):
    '''Zwraca ścieżkę opisu według pełnego ID karty Pokémon TCG.'''
    directory = Path(__file__).resolve().parents[2] / OUTPUT_DIR / "generated"
    return directory / (quote(card_id, safe="") + ".json")


def caption_card(card, image, digest):
    '''
    Zwraca opis i status, zapisując gotowy wynik poza bazą.

    Porównuje ID, URL, skrót skanu, model i polecenie z zapisanym opisem.
    Po przerwaniu generowania poprzedni plik pozostaje nienaruszony.
    '''
    path = description_path(card.id)
    identity = {
        "card_id": card.id, "url": card.image_large, "sha256": digest,
        "model": MODEL_ID, "prompt": PROMPT,
    }
    print("  Sprawdzanie zapisanego opisu", flush=True)
    if path.exists():
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            saved = {}
        if isinstance(saved, dict) and saved.get("description") and all(
            saved.get(k) == v for k, v in identity.items()
        ):
            return saved["description"], "Z pliku"

    start = time.perf_counter()
    description = _describe(image)
    if not description:
        return "Model nie zwrócił opisu.", "Do ponowienia"
    elapsed = time.perf_counter() - start
    record = dict(identity, description=description, seconds=round(elapsed, 2))
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False, suffix=".part") as file:
        file.write(json.dumps(record, ensure_ascii=False).encode("utf-8"))
    Path(file.name).replace(path)
    print(f"  Zapisano {path.name}", flush=True)
    return description, f"{elapsed:.1f} s"
