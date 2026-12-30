"""Import a private Moxfield export or build the public site data."""
import argparse
import csv
import gzip
import json
import shutil
import tempfile
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "collection.jsonl"
BULK = "https://api.scryfall.com/bulk-data/default-cards"
AGENT = "MTGHaves/1.0 (+https://github.com/CollinHerber/mtg-haves-list)"


def import_csv(path):
    inventory = Counter()
    with open(path, newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            # Only allow public inventory attributes. Never include costs, tags or timestamps.
            count = int(row["Tradelist Count"])
            if not 0 <= count <= int(row["Count"]):
                raise ValueError("Invalid tradelist count for " + row["Name"])
            if count == 0 or row["Proxy"].lower() == "true":
                continue
            key = (row["Edition"].lower(), row["Collector Number"], row["Foil"] or "nonfoil",
                   row["Name"], row["Condition"], row["Language"], row["Alter"].lower() == "true")
            inventory[key] += count
    if not inventory:
        raise ValueError("No tradable cards found")
    keys = ("set", "number", "finish", "name", "condition", "language", "alter")
    with INVENTORY.open("w", encoding="utf8", newline="\n") as dest:
        for key, count in sorted(inventory.items()):
            record = dict(zip(keys, key), count=count)
            print(json.dumps(record, ensure_ascii=False, separators=(",", ":")), file=dest)
    print(f"{sum(inventory.values()):,} copies, {len(inventory):,} entries")


def fetch(url):
    return urlopen(Request(url, headers={"User-Agent": AGENT, "Accept": "*/*"}), timeout=100)


def download(folder):
    with fetch(BULK) as response:
        meta = json.load(response)
    archive = folder / "cards.jsonl.gz"
    with fetch(meta["jsonl_download_uri"]) as response, archive.open("wb") as dest:
        shutil.copyfileobj(response, dest)
    return archive, meta["updated_at"][:10]


def card_data(row, card):
    name = row["name"]
    if card["name"] not in (name, f"{name} // {name}") or row["finish"] not in card["finishes"]:
        raise ValueError(f"Check printing {row['set']} #{row['number']}: {name} vs {card['name']}")
    faces = card.get("card_faces") or [card]
    images = [card] if "image_uris" in card else faces
    suffix = "" if row["finish"] == "nonfoil" else "_" + row["finish"]
    return {
        **row, "edition": card["set_name"], "rarity": card["rarity"],
        "type": card.get("type_line") or " // ".join(face.get("type_line", "") for face in faces), "mv": card.get("cmc", faces[0].get("cmc")),
        "colors": "".join(card.get("colors", faces[0].get("colors", []))),
        "text": "\n\n".join(dict.fromkeys(face.get("oracle_text", "") for face in faces)),
        "images": [image["image_uris"]["grid"].split("/grid/")[1] for image in images],
        "usd": card["prices"].get("usd" + suffix), "eur": card["prices"].get("eur" + suffix),
        "tcg": card.get("tcgplayer_etched_id" if suffix == "_etched" else "tcgplayer_id"),
        "market": card.get("cardmarket_id"), "artist": card.get("artist", ""),
    }


def build(archive, date):
    rows = [json.loads(line) for line in INVENTORY.read_text(encoding="utf8").splitlines()]
    needed = {(row["set"], row["number"]) for row in rows}
    matches = {}
    with gzip.open(archive, "rb") as source:
        for line in source:
            card = json.loads(line)
            key = card["set"], card["collector_number"]
            if key in needed:
                matches[key] = card
    if missing := needed - matches.keys():
        raise ValueError(f"Missing prints in Scryfall catalog: {sorted(missing)[:10]}")
    cards = [card_data(row, matches[row["set"], row["number"]]) for row in rows]
    dest = ROOT / "public" / "cards.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps({"date": date, "cards": cards}, ensure_ascii=False,
                               separators=(",", ":")), encoding="utf8")
    print(f"{len(cards):,} matched, {sum(bool(c['usd']) for c in cards):,} with USD prices ({date})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--import-csv", type=Path, help="replace the public inventory")
    parser.add_argument("--archive", type=Path, help="local Scryfall default cards JSONL gzip")
    parser.add_argument("--date", help="snapshot date for local archive (YYYY-MM-DD)")
    args = parser.parse_args()
    if args.archive and not args.date:
        parser.error("--date is required with --archive")
    if args.import_csv:
        import_csv(args.import_csv)
    with tempfile.TemporaryDirectory() as temp:
        if args.archive:
            build(args.archive, args.date)
        else:
            build(*download(Path(temp)))
