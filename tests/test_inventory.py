import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.collection import COLUMNS, ROOT, all_rows, read_inventory


class InventoryTests(unittest.TestCase):
    def test_site_preserves_each_owners_trade_counts(self):
        site = json.loads((ROOT / "public/cards.json").read_text(encoding="utf8"))
        expected = list(all_rows())
        self.assertEqual(len(expected), len(site["cards"]))
        for row, card in zip(expected, site["cards"]):
            self.assertEqual(row, {key: card[key] for key in row})
            self.assertFalse({"Tags", "Purchase Price", "Last Modified"} & card.keys())

    def test_duplicate_and_private_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.csv"
            with path.open("w", newline="", encoding="utf8") as dest:
                writer = csv.writer(dest)
                writer.writerow([*COLUMNS, "Purchase Price"])
                for count, proxy in [(1, False), (2, False), (0, False), (2, True)]:
                    writer.writerow([3, count, "sld", "1", "foil", "A, B", "Good", "English",
                                     False, proxy, "100"])
            row, = read_inventory(path, "Levi")
            self.assertEqual(row["count"], 3)
            self.assertEqual(row["owner"], "Levi")
            self.assertNotIn("Purchase Price", row)
