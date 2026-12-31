"""Embed the approved vocabulary in the single-file viewer."""
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from dot_draftcheck.card import DENIALS, OFFERS, STOCK

path = root / "DraftCheck.html"
text = path.read_text(encoding="utf-8")
prefix, tail = text.split("/*POLICY*/")
_, suffix = tail.split("/*END*/")
vocab = json.dumps(dict(stock=STOCK, denials=DENIALS, offers=OFFERS)).replace("<", r"\u003c")
expected = prefix + "/*POLICY*/" + vocab + "/*END*/" + suffix
if "--check" in sys.argv:
    if text != expected:
        sys.exit("Run python tools/sync_ui.py")
else:
    path.write_text(expected, encoding="utf-8")
