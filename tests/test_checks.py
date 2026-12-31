"""Behavioral tests independent of the saved example reports."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from dot_draftcheck import CardError, check, loads

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def read(path):
    return path.read_text(encoding="utf-8")


def run_cli(*args, data=b""):
    return subprocess.run([sys.executable, "-m", "dot_draftcheck", *args],
                          input=data, capture_output=True, check=False)


class Examples(unittest.TestCase):
    def test_twenty_complete_reports(self):
        folders = sorted(d for d in (EXAMPLES / "cases").iterdir() if d.is_dir())
        self.assertEqual(len(folders), 20)
        for folder in folders:
            with self.subTest(folder=folder.name):
                result = check(loads(read(folder / "card.json")),
                               read(folder / "draft.txt"), name="draft.txt")
                self.assertEqual([result], json.loads(read(folder / "expected.json")))
                self.assertIs(result["publication_authorized"], False)


class Checks(unittest.TestCase):
    def setUp(self):
        self.card = loads(read(EXAMPLES / "bookend.json"))
        self.good = read(EXAMPLES / "bookend-fixed.txt")
        self.measure = dict(id="mass", facts=[], quantities=[
            dict(id="net", value="25.0", units=["kg", "kilograms"], source="Scale")])

    def codes(self, draft, card=None):
        return [x["code"] for x in check(self.card if card is None else card, draft)["issues"]]

    def test_arbitrary_identifiers_and_literals(self):
        card = dict(id="Guide", facts=[dict(id="edition:beta", statement="C++ (beta)",
                                             status="verified", source="Guide", required=True)])
        self.assertEqual(self.codes("C++  (BETA)!", card), [])
        self.assertEqual(self.codes("C beta", card), ["MISSING_FACT"])

    def test_positions_with_unicode_and_blank_line(self):
        draft = "\ufeffOne bookend.\r\n\r\nMissing felt pad. 🧩 Buy now!"
        issue, = check(self.card, draft)["issues"]
        self.assertEqual((issue["line"], issue["column"], issue["match"]), (3, 21, "Buy"))
        self.assertEqual(issue["excerpt"], draft.splitlines()[2])

    def test_omission_has_no_invented_location(self):
        issue, = check(self.card, "Single bookend.")["issues"]
        self.assertEqual(issue["rule"], "base")
        for field in ("line", "column", "excerpt", "match"):
            self.assertIsNone(issue[field])

    def test_missing_and_negated_defects(self):
        for line in ("No missing felt pad", "Felt pad is not missing",
                     "Felt pad is no longer missing"):
            with self.subTest(line=line):
                self.assertEqual(self.codes("One bookend.\n" + line),
                                 ["DEFECT_DENIED", "MISSING_DEFECT"])

    def test_defect_cannot_be_erased_by_positive_copy(self):
        self.assertEqual(self.codes(self.good + "Flawless."), ["DEFECT_DENIED"])

    def test_alias_and_case(self):
        self.assertEqual(self.codes("1 BOOKEND\nFELT  PAD MISSING"), [])

    def test_multiple_defects(self):
        self.card["facts"].append(dict(id="edge", statement="chipped", status="verified",
                                       source="Inspection"))
        self.card["defects"].append("edge")
        self.assertEqual(self.codes(self.good), ["MISSING_DEFECT"])
        self.assertEqual(self.codes(self.good + "Chipped."), [])

    def test_word_boundaries(self):
        self.assertEqual(self.codes(self.good + "Buyer. Unavailable. Rarer."), [])

    def test_repeated_conflicts(self):
        self.assertEqual(self.codes(self.good + "Two bookends. A pair."),
                         ["CONTRADICTION", "CONTRADICTION"])

    def test_status_blocks_all_non_available(self):
        for status in ("held", "reserved", "unknown", "sold", "withdrawn"):
            self.card["availability"] = status
            with self.subTest(status=status):
                self.assertEqual(self.codes("One bookend. Missing felt pad. Take it home today."),
                                 ["BLOCKED_ACTION"])

    def test_negative_status(self):
        self.assertEqual(self.codes(self.good + "Not reserved."), ["STATUS_CONFLICT"])
        self.assertEqual(self.codes(self.good + "Not available. Do not buy."), [])

    def test_state_update(self):
        self.card["availability"] = "available"
        self.assertEqual(self.codes(self.good + "Buy now."), ["STATUS_CONFLICT"])

    def test_unknown_and_disputed_are_review(self):
        for state in ("unknown", "disputed", "unverified"):
            self.card["facts"][2]["status"] = state
            self.assertEqual(self.codes(self.good + "Handmade."), ["UNCERTAIN_FACT"])

    def test_hedged_defect_needs_review_and_disclosure(self):
        self.assertEqual(self.codes("Single bookend. Possibly missing felt pad."),
                         ["CHECK_CONTEXT", "MISSING_DEFECT"])

    def test_empty_draft(self):
        self.assertIn("EMPTY_DRAFT", self.codes("\n \t"))

    def test_custom_unit_format(self):
        self.assertEqual(self.codes("25 kg, 25,00-KG, 25.0–kilograms, 25kg", self.measure), [])

    def test_correct_and_incorrect_measurements(self):
        self.assertEqual(self.codes("25 kg\n250 kg", self.measure), ["QUANTITY_MISMATCH"])

    def test_edit_source_only(self):
        self.measure["quantities"][0]["value"] = "250"
        self.assertEqual(self.codes("250 kg", self.measure), [])
        self.assertEqual(self.codes("25 kg", self.measure), ["QUANTITY_MISMATCH"])

    def test_exact_decimal(self):
        self.assertEqual(self.codes("25.0000000000000001 kg", self.measure),
                         ["QUANTITY_MISMATCH"])

    def test_unrecognized_unit(self):
        self.assertEqual(self.codes("25 mg", self.measure), ["UNBOUND_NUMBER"])

    def test_no_network_or_mutation(self):
        copy = deepcopy(self.card)
        with patch("socket.socket", side_effect=AssertionError("network")):
            a = check(self.card, self.good)
            self.assertEqual(a, check(self.card, self.good))
        self.assertEqual(copy, self.card)

    def test_card_errors(self):
        f = self.card["facts"][0]
        for change in ({"unexpected": 1}, {"facts": [f, f]}, {"defects": ["ghost"]},
                       {"facts": [dict(f, source="")]}, {"availability": "typo"},
                       {"facts": [dict(f, required=1)]}, {"defects": ["origin"]},
                       {"facts": [dict(f, contradicts=[f["statement"]])]},
                       {"facts": [dict(f, status="unknown")]}, {"facts": []},
                       {"review": ["Rare", "rare"]}, {"states": [{}]}):
            with self.subTest(change=change), self.assertRaises(CardError):
                check({**self.card, **change}, "Draft")

    def test_duplicate_units_need_labels(self):
        row = self.measure["quantities"][0]
        self.measure["quantities"].append(dict(row, id="gross"))
        with self.assertRaises(CardError):
            check(self.measure, "25 kg")

    def test_json_errors(self):
        for data in ('{"a":0,"a":1}', '[]', '{"facts":NaN}', '{', '{}'):
            with self.subTest(data=data), self.assertRaises(CardError):
                loads(data)


class Commands(unittest.TestCase):
    card = EXAMPLES / "bookend.json"
    good = EXAMPLES / "bookend-fixed.txt"
    bad = EXAMPLES / "bookend-bad.txt"

    def test_pass(self):
        result = run_cli(self.card, self.good)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"PASS", result.stdout)

    def test_batch(self):
        result = run_cli("--json", self.card, self.good, self.bad, self.good)
        self.assertEqual(result.returncode, 1)
        self.assertEqual([r["result"] for r in json.loads(result.stdout)],
                         ["PASS", "FAIL", "PASS"])

    def test_stdin_review(self):
        result = run_cli(self.card, "-", data=self.good.read_bytes() + b"Rare.")
        self.assertEqual(result.returncode, 3)
        self.assertIn(b"REVIEW_PHRASE", result.stdout)

    def test_io_error(self):
        result = run_cli("--json", self.card, self.good, EXAMPLES / "absent.txt")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"Traceback", result.stderr)

    def test_bad_data(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_bytes(b'{"id": "A",}')
            result = run_cli(path, self.good)
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"line 1 column", result.stderr)
        for data in (b"\xff", b"a\x00b"):
            self.assertEqual(run_cli(self.card, "-", data=data).returncode, 2)
