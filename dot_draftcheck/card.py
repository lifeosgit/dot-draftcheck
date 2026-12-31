"""Strict input validation. Rules are data, never scripts or user regexes."""
import json
import re


class CardError(ValueError):
    """The card cannot be used safely for a consistency check."""


STOCK = {
    "available": ["available", "in stock", "for sale"],
    "reserved": ["reserved"],
    "held": ["on hold", "held"],
    "sold": ["sold", "sold out"],
    "withdrawn": ["withdrawn", "off the market"],
    "unknown": ["availability unknown"],
}
OFFERS = ["buy", "order now", "place an order", "purchase", "make an offer",
          "message me to buy", "dm to buy", "add to cart", "claim it", "place a bid",
          "contact me to buy", "available for pickup", "send an offer", "order today", "message me for pickup", "dm me to purchase", "dm me if you want it"]
DENIALS = ["no defects", "no damage", "no flaws", "nothing missing",
           "flawless", "defect-free", "perfect condition", "undamaged", "free of defects", "defect free", "damage-free"]


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CardError(f"Duplicate JSON key {key!r}")
        result[key] = value
    return result


def _invalid(token):
    raise CardError(f"Invalid JSON constant {token}")


def loads(text):
    """Decode a UTF-8 JSON card and reject ambiguous input."""
    try:
        card = json.loads(text.removeprefix("\ufeff"), object_pairs_hook=_unique,
                          parse_constant=_invalid)
    except (json.JSONDecodeError, RecursionError, ValueError) as exc:
        raise CardError(str(exc)) from exc
    validate(card)
    return card


def _fields(obj, path, required, optional=""):
    if not isinstance(obj, dict):
        raise CardError(f"{path} must be an object")
    missing = set(required.split()) - obj.keys()
    extra = obj.keys() - set((required + " " + optional).split())
    if missing or extra:
        raise CardError(f"{path} missing {sorted(missing)}, unexpected {sorted(extra)}")


def _text(value, path):
    if (not isinstance(value, str) or not value.strip() or value != value.strip()
            or len(value.splitlines()) != 1 or "\x00" in value
            or re.search(r"[\ud800-\udfff]", value)):
        raise CardError(f"{path} must be nonempty, trimmed, single-line text")
    return value


def _list(value, path):
    if not isinstance(value, list):
        raise CardError(f"{path} must be a list")
    return value


def _words(values, path, required=False):
    values = _list(values, path)
    if required and not values:
        raise CardError(f"{path} cannot be empty")
    keys = {" ".join(_text(v, path).casefold().split()) for v in values}
    if len(keys) != len(values):
        raise CardError(f"Duplicate entry in {path}")
    return keys


def validate(card):
    _fields(card, "card", "id facts", "defects availability offers denials "
            "quantities states review review_unmatched")
    _text(card["id"], "id")
    if type(card.get("review_unmatched", False)) is not bool:
        raise CardError("review_unmatched must be boolean")
    for key in ("review", "offers", "denials", "defects"):
        _words(card.get(key, []), key)
    if "availability" in card:
        if _text(card["availability"], "availability") not in STOCK:
            raise CardError(f"availability must be one of {list(STOCK)}")
    elif "offers" in card:
        raise CardError("offers needs availability")
    ids, verified, accepted, rejected = {"@availability"}, set(), set(), set()
    quantity_keys = set()
    for group in ("facts", "quantities", "states"):
        for i, row in enumerate(_list(card.get(group, []), group)):
            path = f"{group}[{i}]"
            required, optional = {
                "facts": ("statement status", "aliases contradicts"),
                "quantities": ("value units", "labels"),
                "states": ("current choices", "blocked"),
            }[group]
            _fields(row, path, "id source " + required, optional + " required")
            key = _text(row["id"], path + ".id")
            if key.casefold() in ids:
                raise CardError(f"Duplicate ID {key}")
            ids.add(key.casefold())
            _text(row["source"], path + ".source")
            if type(row.get("required", False)) is not bool:
                raise CardError(f"{path}.required must be boolean")
            if group == "facts":
                if row["status"] not in ("verified", "unknown", "unverified", "disputed"):
                    raise CardError(f"{path}.status is invalid")
                aliases = _list(row.get("aliases", []), path + ".aliases")
                phrases = _words([row["statement"], *aliases], path + ".statement")
                opposites = _words(row.get("contradicts", []), path + ".contradicts")
                if row["status"] == "verified":
                    verified.add(key)
                    accepted.update(phrases)
                    rejected.update(opposites)
                else:
                    if row.get("required"):
                        raise CardError(f"{key} cannot require uncertain evidence")
                    rejected.update(phrases | opposites)
            elif group == "quantities":
                if not re.fullmatch(r"[+-]?[0-9]+(?:[.,][0-9]+)?",
                                    _text(row["value"], path + ".value")):
                    raise CardError(f"{path}.value must be a decimal string")
                units = _words(row["units"], path + ".units", True)
                labels = _words(row.get("labels", []), path + ".labels")
                pairs = {(u, label) for u in units for label in labels or {None}}
                if pairs & quantity_keys:
                    raise CardError(f"{path} needs distinct labels for shared units")
                quantity_keys.update(pairs)
            else:
                choices = row["choices"]
                current = _text(row["current"], path + ".current")
                if not isinstance(choices, dict) or current not in choices:
                    raise CardError(f"{path}.current needs a matching choice")
                seen = set()
                for name, phrases in choices.items():
                    _text(name, path + ".choices")
                    words = _words(phrases, path + ".choices", True)
                    if seen & words:
                        raise CardError(f"{path} has ambiguous state phrases")
                    seen.update(words)
                blocked = row.get("blocked", {})
                if not isinstance(blocked, dict) or not blocked.keys() <= choices.keys():
                    raise CardError(f"{path}.blocked needs known states")
                for phrases in blocked.values():
                    _words(phrases, path + ".blocked")
    if accepted & rejected:
        raise CardError(f"Conflicting fact phrases {sorted(accepted & rejected)}")
    if not set(card.get("defects", [])) <= verified:
        raise CardError("Each defect must reference a verified fact ID")
    if len(ids) == 1 and "availability" not in card and not card.get("review"):
        raise CardError("The card has no rules")
