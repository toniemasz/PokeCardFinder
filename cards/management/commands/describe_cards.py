'''
Wznawialne generowanie i eksport opisów ilustracji.

Command.add_arguments udostępnia wybór karty, limit i sam eksport.
Command.handle uzupełnia brakujące opisy i buduje jeden plik JSONL.
'''

import json
import re
from http.client import HTTPException
from urllib.error import HTTPError

from django.conf import settings
from django.core.files import locks
from django.core.management.base import BaseCommand, CommandError

from cards.models import Card
from cards.services.illustrations import (
    MODEL_ID, OUTPUT_DIR, PROMPT, caption_card, description_path, scan_card,
)


DIRECTORY = settings.BASE_DIR / OUTPUT_DIR


def _saved(card):
    path = description_path(card.id)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None
    if (
        isinstance(data, dict)
        and data.get("card_id") == card.id
        and data.get("url") == card.image_large
        and data.get("model") == MODEL_ID
        and data.get("prompt") == PROMPT
        and isinstance(data.get("description"), str)
        and data["description"].strip()
        and re.fullmatch("[0-9a-f]{64}", str(data.get("sha256")))
    ):
        return data
    return None


def _export(cards):
    output = DIRECTORY / "cards.jsonl"
    temp = output.with_suffix(".part")
    count = 0
    with temp.open("w", encoding="utf-8") as file:
        for card in cards:
            saved = _saved(card)
            if not saved:
                continue
            row = {
                "card_id": card.id, "name": card.name, "number": card.number,
                "set_id": card.set_id, "set_name": card.set.name,
                "image_url": card.image_large, "sha256": saved["sha256"],
                "model": MODEL_ID, "verified": False,
                "description": saved["description"],
            }
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
            count += 1
    if not count:
        temp.unlink()
        return "Brak opisów do eksportu."
    temp.replace(output)
    return f"Wyeksportowano {count}/{len(cards)} kart do {output}"


class Command(BaseCommand):
    help = "Generuje opisy ilustracji kart i eksportuje gotowe wyniki do JSONL."

    def add_arguments(self, parser):
        '''Pozwala ograniczyć generowanie lub tylko zebrać ukończone wyniki.'''
        parser.add_argument("--card-id", help="ID jednej karty Pokémon TCG.")
        parser.add_argument("--limit", type=int, help="Maksymalna liczba prób dla brakujących kart.")
        parser.add_argument("--export-only", action="store_true", help="Pomiń model i sieć.")

    def handle(self, *args, **options):
        '''
        Pomija zapisane opisy zgodne z ID, adresem, modelem i poleceniem.

        Ctrl+C kończy pracę po zachowaniu ukończonych wyników. Eksport
        obejmuje cały dostępny katalog, również przy wyborze jednej karty.
        '''
        limit = options["limit"]
        if limit is not None and limit < 1:
            raise CommandError("Limit musi być dodatni.")
        cards = list(Card.objects.select_related("set").order_by("id"))
        if not cards:
            raise CommandError("Brak kart. Najpierw uruchom import_data.")
        target = options["card_id"]
        if target and not any(card.id == target for card in cards):
            raise CommandError(f"Nieznana karta {target}.")

        DIRECTORY.mkdir(parents=True, exist_ok=True)
        with (DIRECTORY / "generate.lock").open("a") as lock:
            if not locks.lock(lock, locks.LOCK_EX | locks.LOCK_NB):
                raise CommandError("Inny proces już generuje opisy.")
            if not options["export_only"]:
                pending = [
                    card for card in cards
                    if (not target or card.id == target) and not _saved(card)
                ]
                self.stdout.write(f"Brakujące opisy w wybranym zakresie: {len(pending)}")
                try:
                    self._generate(pending[:limit])
                except KeyboardInterrupt:
                    self.stdout.write("Przerwano. Ponów tę samą komendę, aby wznowić.")
                finally:
                    self.stdout.write(_export(cards))
            else:
                self.stdout.write(_export(cards))

    def _generate(self, pending):
        failed = 0
        for index, card in enumerate(pending, 1):
            self.stdout.write(f"[{index}/{len(pending)}] {card.id} · {card.name}")
            try:
                image, digest = scan_card(card)
            except (OSError, ValueError, HTTPException) as exc:
                failed += 1
                self.stderr.write(f"{card.id}: {exc}")
                if isinstance(exc, HTTPError) and exc.code in (403, 429):
                    break
                continue
            _, status = caption_card(card, image, digest)
            self.stdout.write(status)
            if status == "Do ponowienia":
                failed += 1
        if failed:
            raise CommandError(f"Nieudane próby: {failed}. Ponów komendę później.")
