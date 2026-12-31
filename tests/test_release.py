"""Regression probes from the independent review of 0.1.0."""
import unittest
from dot_draftcheck import check, CardError


class Release(unittest.TestCase):
    stock = dict(id="audit", facts=[], availability="reserved")

    def test_empty_policy(self):
        with self.assertRaises(CardError):
            check(dict(id="empty", facts=[]), "Anything")
        self.assertEqual(check(dict(id="review", facts=[], review=["rare"]), "Rare")["result"], "REVIEW")

    def test_negated_status(self):
        for phrase in ("It isn’t currently reserved.", "Not currently reserved."):
            self.assertEqual(check(self.stock, phrase)["issues"][0]["code"], "STATUS_CONFLICT")

    def test_rhetorical_question(self):
        self.assertEqual(check(self.stock, "Why not buy now?")["result"], "REVIEW")
        self.assertEqual(check(self.stock, "Do not buy.")["result"], "PASS")

    def test_denied_disclosure(self):
        card = dict(id="pad", defects=["base"], facts=[
            dict(id="base", status="verified", source="inspection", statement="missing felt pad")])
        result = check(card, "There is no longer a missing felt pad.")
        self.assertEqual([x["code"] for x in result["issues"]], ["DEFECT_DENIED", "MISSING_DEFECT"])

    def test_quantity_sign_and_bounds(self):
        card = dict(id="scale", facts=[], quantities=[
            dict(id="mass", units=["kg"], value="12", required=True, source="scale")])
        for text in ("−12 kg", "> 12 kg", "more than 12 kg", "≤12 kg"):
            with self.subTest(text=text):
                issues = check(card, text)["issues"]
                self.assertEqual(issues[-1]["code"], "MISSING_VALUE")
                self.assertEqual(issues[0]["match"], "−12 kg" if text.startswith("−") else "12 kg")
        self.assertEqual(check(card, "12.0 kg")["result"], "PASS")

    def test_defect_synonym(self):
        c = dict(id="toy", defects=["edge"], facts=[
            dict(id="edge", status="verified", source="inspection", statement="chipped")])
        self.assertEqual(check(c, "Chipped. Free of defects.")["result"], "FAIL")
