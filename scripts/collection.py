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
INVENTORY = ROOT / "collections"
OWNERS = ("Levi", "Collin", "Tyler", "Katie")
COLUMNS = ("Count", "Tradelist Count", "Edition", "Collector Number", "Foil", "Name",
           "Condition", "Language", "Alter", "Proxy")
BULK = "https://api.scryfall.com/bulk-data/default-cards"
AGENT = "MTGHaves/1.0 (+https://github.com/CollinHerber/mtg-haves-list)"


def read_inventory(path, owner):
    inventory = Counter()
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        missing = set(COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
        for row in reader:
            if None in row or any(row[col] is None for col in COLUMNS):
                raise ValueError(f"{path.name} line {reader.line_num}: malformed CSV")
            # Only allow public inventory attributes. Never include costs, tags or timestamps.
            count = int(row["Tradelist Count"])
            if not 0 <= count <= int(row["Count"]):
                raise ValueError("Invalid tradelist count for " + row["Name"])
            if count == 0 or row["Proxy"].lower() == "true":
                continue
            key = (row["Edition"].lower(), row["Collector Number"], row["Foil"] or "nonfoil",
                   row["Name"], row["Condition"], row["Language"], row["Alter"].lower() == "true")
            inventory[key] += count
    keys = ("set", "number", "finish", "name", "condition", "language", "alter")
    return [dict(zip(keys, key), count=count, owner=owner) for key, count in sorted(inventory.items())]


def import_csv(path, owner):
    rows = read_inventory(path, owner)
    if not rows:
        raise ValueError("No tradable cards found. Check Moxfield's Tradelist Count.")
    INVENTORY.mkdir(exist_ok=True)
    with (INVENTORY / f"{owner.lower()}.csv").open("w", encoding="utf8", newline="") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(COLUMNS)
        for row in rows:
            writer.writerow([row["count"], row["count"], row["set"], row["number"],
                             "" if row["finish"] == "nonfoil" else row["finish"], row["name"],
                             row["condition"], row["language"], row["alter"], False])


def all_rows():
    files = {owner: INVENTORY / f"{owner.lower()}.csv" for owner in OWNERS}
    unexpected = set(INVENTORY.glob("*.csv")) - set(files.values())
    if unexpected:
        raise ValueError(f"Unexpected CSVs: {unexpected}")
    for owner, path in files.items():
        rows = read_inventory(path, owner)
        print(f"{owner}: {sum(row['count'] for row in rows):,} copies, {len(rows):,} entries")
        yield from rows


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
    rows = list(all_rows())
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
    dest.write_text(json.dumps({"date": date, "owners": OWNERS, "cards": cards}, ensure_ascii=False,
                               separators=(",", ":")), encoding="utf8")
    print(f"{len(cards):,} matched, {sum(bool(c['usd']) for c in cards):,} with USD prices ({date})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", choices=OWNERS, type=str.capitalize)
    parser.add_argument("--import-csv", type=Path, help="replace the public inventory")
    parser.add_argument("--archive", type=Path, help="local Scryfall default cards JSONL gzip")
    parser.add_argument("--date", help="snapshot date for local archive (YYYY-MM-DD)")
    args = parser.parse_args()
    if args.archive and not args.date:
        parser.error("--date is required with --archive")
    if args.import_csv:
        if not args.owner:
            parser.error("--owner is required with --import-csv")
        import_csv(args.import_csv, args.owner)
    with tempfile.TemporaryDirectory() as temp:
        if args.archive:
            build(args.archive, args.date)
        else:
            build(*download(Path(temp)))
