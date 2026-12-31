import json
from pathlib import Path
import unittest

from dot_draftcheck import check, loads, __version__

ROOT = Path(__file__).resolve().parents[1]


class Bridge(unittest.TestCase):
    def test_product_identity(self):
        record = json.loads((ROOT / "product.json").read_text(encoding="utf-8"))
        self.assertEqual(record["version"], __version__)
        self.assertFalse(record["publication_authorized"])
        self.assertTrue((ROOT / record["entrypoints"]["quick"]).is_file())

    def test_exported_browser_card(self):
        card = loads((ROOT / "examples" / "quick-card.json").read_text(encoding="utf-8"))
        bad = "One bookend.\nAll pads present.\nReserved. Buy now!"
        fixed = "One bookend.\nMissing felt pad.\nReserved."
        self.assertEqual(check(card, bad)["errors"], 3)
        self.assertEqual(check(card, fixed)["result"], "PASS")
        self.assertEqual(check(card, fixed + " Handmade.")["result"], "REVIEW")
        self.assertEqual(check(card, bad), check(card, bad))
