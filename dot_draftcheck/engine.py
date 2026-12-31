"""Deterministic, line-oriented checks with explicit uncertainty."""
import re
from decimal import Decimal
from functools import lru_cache

from .card import DENIALS, OFFERS, STOCK, validate

NEGATION = re.compile(
    r"\b(?:no|not|never|without|neither|isn['’]t|aren['’]t|don['’]t|cannot|"
    r"can['’]t|no longer|not currently|not yet|not a|not an|not for|no longer an?|isn['’]t currently|aren['’]t currently)\s+$", re.I)
HEDGE = re.compile(r"\b(?:maybe|possibly|perhaps|might be|may be|likely|about|"
                   r"approximately|roughly|apparently)\s+$", re.I)
NUMBER = r"(?<![\w.,+\-])(?P<number>[+−-]?[0-9]+(?:[.,][0-9]+)?)\s*(?:[-‐‑‒–—]\s*)?"


def _literal(text):
    return r"\s+".join(map(re.escape, text.split()))


@lru_cache(maxsize=256)
def _pattern(words, numeric=False):
    options = "|".join(_literal(w) for w in sorted(words, key=len, reverse=True))
    prefix = NUMBER if numeric else r"(?<!\w)"
    return re.compile(prefix + "(?P<term>" + options + r")(?!\w)", re.I)


def _matches(line, words):
    return _pattern(tuple(words)).finditer(line) if words else ()


def _context(line, match):
    prefix = line[:match.start()]
    if re.search(r"\bwhy\s+not\s+$", prefix, re.I):
        return "uncertain"
    if "number" in match.re.groupindex and re.search(
            r"(?:[<>≤≥≈~]|[<>]=|\b(?:more than|less than|at least|at most|over|under|up to))\s*$",
            prefix, re.I):
        return "uncertain"
    if NEGATION.search(prefix):
        return "negative"
    if HEDGE.search(prefix) or line[match.end():].lstrip().startswith("?"):
        return "uncertain"
    return "positive"


def _negated_phrases(words):
    """Recognize inserted negation such as 'pad is not missing'."""
    for word in words:
        parts = word.split()
        for index, part in enumerate(parts[:-1], 1):
            if part.casefold() in {"is", "was", "are", "were", "has", "have"}:
                for negation in ("not", "no longer"):
                    yield " ".join(parts[:index] + [negation] + parts[index:])


def _decimal(value):
    return Decimal(value.replace(",", ".").replace("−", "-"))


def _labelled(row, line, match):
    for label in row.get("labels", []):
        token = _literal(label)
        if (re.search(r"(?<!\w)" + token + r"(?:\s+is)?\s*[:=]?\s*$",
                      line[:match.start()], re.I)
                or re.match(r"\s+" + token + r"(?!\w)", line[match.end():], re.I)):
            return True
    return False


def _measurements(line, quantities):
    units = [unit for row in quantities for unit in row["units"]]
    if not units:
        return
    for match in _pattern(tuple(units), True).finditer(line):
        same = [row for row in quantities if any(
            re.fullmatch(_literal(u), match["term"], re.I) for u in row["units"])]
        named = [row for row in same if _labelled(row, line, match)]
        candidates = named or [row for row in same if not row.get("labels")]
        yield match, candidates[0] if len(candidates) == 1 else None, same


def check(card, text, *, name="<draft>"):
    """Return a JSON-ready report for one draft. Never modify either input."""
    validate(card)
    if not isinstance(text, str) or "\x00" in text:
        raise ValueError("Expected a text draft without NUL characters")
    lines = text.removeprefix("\ufeff").splitlines()
    issues, seen = [], set()
    defects = set(card.get("defects", []))
    quantities = card.get("quantities", [])
    states = list(card.get("states", []))
    if "availability" in card:
        current = card["availability"]
        offers = OFFERS + card.get("offers", [])
        states.append(dict(id="@availability", current=current, choices=STOCK,
                           blocked={current: offers} if current != "available" else {}))

    def add(code, rule, message, loc=None, severity="error"):
        n, match = loc if loc else (None, None)
        issues.append(dict(code=code, severity=severity, rule=rule, message=message,
                           line=n, column=match.start() + 1 if match else None,
                           match=match[0] if match else None,
                           excerpt=lines[n-1] if n else None))

    def review(code, rule, message, loc):
        add(code, rule, message, loc, "review")

    if not text.removeprefix("\ufeff").strip():
        add("EMPTY_DRAFT", None, "Supply a nonempty draft.")

    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        before = len(issues)
        covered = False
        for fact in card["facts"]:
            key = fact["id"]
            positive = [fact["statement"], *fact.get("aliases", [])]
            for opposite, words in (
                (False, positive),
                (True, [*fact.get("contradicts", []), *_negated_phrases(positive)]),
            ):
                for match in _matches(line, words):
                    loc = n, match
                    context = _context(line, match)
                    if fact["status"] != "verified":
                        review("UNCERTAIN_FACT", key, f"Evidence is {fact['status']}.", loc)
                    elif context == "uncertain" or (opposite and context == "negative"):
                        review("CHECK_CONTEXT", key, "Check the wording against the source.", loc)
                    elif opposite or context == "negative":
                        add("DEFECT_DENIED" if key in defects else "CONTRADICTION",
                            key, f"Expected {fact['statement']!r}.", loc)
                    else:
                        seen.add(key)
                        covered = True

        if defects:
            for match in _matches(line, DENIALS + card.get("denials", [])):
                if _context(line, match) == "positive":
                    add("DEFECT_DENIED", sorted(defects)[0],
                        "Check disclosed defects " + ", ".join(sorted(defects)) + ".", (n, match))
                else:
                    review("CHECK_CONTEXT", None, "Check this condition claim.", (n, match))

        numbers = set()
        for match, row, same in _measurements(line, quantities):
            numbers.add(match.span("number"))
            loc = n, match
            if row is None:
                ids = ", ".join(r["id"] for r in same)
                review("AMBIGUOUS_QUANTITY", None, "Add a label to identify " + ids + ".", loc)
                continue
            key = row["id"]
            if _context(line, match) != "positive":
                review("CHECK_CONTEXT", key, "Check this quantity against its source.", loc)
            elif _decimal(match["number"]) != _decimal(row["value"]):
                add("QUANTITY_MISMATCH", key,
                    f"Expected {row['value']} {row['units'][0]}.", loc)
            else:
                seen.add(key)
                covered = True

        if quantities:
            # An unrecognized number might use a different unit or a range.
            for match in re.finditer(r"(?<![0-9])[+−-]?[0-9]+(?:[.,][0-9]+)?", line):
                if match.span() not in numbers:
                    review("UNBOUND_NUMBER", None, "Check this number and its unit.", (n, match))

        for state in states:
            key, current = state["id"], state["current"]
            choices = state["choices"]
            terms = [term for words in choices.values() for term in words]
            for match in _matches(line, terms):
                loc = n, match
                correct = any(re.fullmatch(_literal(w), match[0], re.I)
                              for w in choices[current])
                context = _context(line, match)
                if context == "uncertain":
                    review("CHECK_CONTEXT", key, f"Confirm status {current!r}.", loc)
                elif correct == (context == "negative"):
                    add("STATUS_CONFLICT", key, f"Current status is {current!r}.", loc)
                elif correct:
                    seen.add(key)
                    covered = True
                else:
                    covered = True  # A negated alternative does not assert the current state.
            for match in _matches(line, state.get("blocked", {}).get(current, [])):
                context = _context(line, match)
                if context == "positive":
                    add("BLOCKED_ACTION", key, f"Action blocked while {current!r}.", (n, match))
                elif context == "uncertain":
                    review("CHECK_CONTEXT", key, "Check the proposed action.", (n, match))

        for match in _matches(line, card.get("review", [])):
            review("REVIEW_PHRASE", None, "Verify this claim manually.", (n, match))
        if card.get("review_unmatched") and not covered and before == len(issues):
            review("UNMATCHED_LINE", None, "No matching evidence on this line.",
                   (n, re.search(r"\S.*", line)))

    for fact in card["facts"]:
        key = fact["id"]
        if key in seen:
            continue
        if key in defects or fact.get("required"):
            add("MISSING_DEFECT" if key in defects else "MISSING_FACT", key,
                f"Include {fact['statement']!r} or an approved alias.")
    for row in quantities + states:
        if row.get("required") and row["id"] not in seen:
            expected = row["current"] if "current" in row else row["value"] + " " + row["units"][0]
            add("MISSING_VALUE", row["id"], f"Include the verified value {expected!r}.")

    issues.sort(key=lambda i: (i["line"] is None, i["line"], i["column"], i["code"]))
    errors = sum(i["severity"] == "error" for i in issues)
    return dict(card=card["id"], draft=str(name), publication_authorized=False,
                result="FAIL" if errors else "REVIEW" if issues else "PASS",
                errors=errors, reviews=len(issues)-errors, issues=issues)
