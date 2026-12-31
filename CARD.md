# Card reference for 0.2.0

## Rules shared by all cards

The root is a JSON object. Supply a nonempty `id` and a `facts` array. An
empty array is valid if another check is present. Optional fields are listed
below. Unknown keys and duplicate JSON keys are errors. Text fields must be
nonempty, single-line and trimmed. Rule IDs are unique across facts,
quantities and states, ignoring case. Use the exact spelling in references.
`@availability` is reserved. Use JSON booleans, not quoted values.

A `source` is a human-readable reference. It is never opened or fetched.
Supply it on every fact, quantity and state. Treat numeric rules and current
states as confirmed by the card author. For uncertain evidence, use a fact
with a non-verified status. `required` defaults to false on every rule.
Required evidence must appear in each draft. A valid occurrence does not
cancel an incorrect occurrence elsewhere.

## Facts and defects

| Field | Interpretation |
| --- | --- |
| `id`, `source`, `statement` | Identify the rule, its basis and an accepted literal phrase. |
| `status` | `verified` enables checks. Mentions of `unknown`, `unverified` or `disputed` evidence go to review. |
| `aliases` | Optional list of other accepted phrases. |
| `contradicts` | Optional list of conflicting phrases. Add likely wrong counts, names, locations and claims here. |
| `required` | Set to true for mandatory verified claims. |

Top-level `defects` lists verified fact IDs. Every listed defect is required,
even if the fact omits `required`. An explicit denial or a general condition
claim such as “no defects” triggers `DEFECT_DENIED`. Extend the built-in list
with `denials`. Removing the denial alone does not supply the disclosure.
Missing claims produce `MISSING_DEFECT` or `MISSING_FACT`. Other conflicting
phrases produce `CONTRADICTION`. A phrase cannot be both accepted and
rejected by verified rules. Avoid partially overlapping phrases across rules.

## Status policies

Omit `availability` for a non-sales draft. Setting it activates English stock
phrases and purchase checks. Only `available` allows an invitation to buy.

| Current value | Recognized state phrases |
| --- | --- |
| `available` | available, in stock, for sale |
| `reserved` | reserved |
| `held` | on hold, held |
| `sold` | sold, sold out |
| `withdrawn` | withdrawn, off the market |
| `unknown` | availability unknown |

Use the optional `offers` array to extend the purchase phrases. The exact
built-in lists are in [card.py](dot_draftcheck/card.py). Stock wording is
optional. To require a state or define another domain, use `states`.

```json
{
  "id": "library-hours-r2",
  "facts": [],
  "states": [
    {
      "id": "access",
      "source": "Facilities bulletin",
      "current": "closed",
      "choices": {"open": ["doors open"], "closed": ["doors closed", "closed today"]},
      "blocked": {"closed": ["visit us today", "walk in"]},
      "required": true
    }
  ]
}
```

Each `choices` key maps to nonempty phrases. `current` must match a key.
Optional `blocked` maps state keys to prohibited actions. Only the current
state's list applies. Other states trigger `STATUS_CONFLICT`. Prohibited
actions trigger `BLOCKED_ACTION`. A required state needs an affirmative phrase.
Negating a different state is insufficient. Use multiple state rules for
independent dimensions such as registration and building access.

## Numeric comparisons

```json
{
  "id": "panel-r1",
  "facts": [],
  "quantities": [
    {"id":"width","source":"Drawing","value":"8","units":["in","inches"],"labels":["width","wide"]},
    {"id":"depth","source":"Drawing","value":"4","units":["in","inches"],"labels":["depth","deep"]}
  ]
}
```

Use a signed or unsigned decimal string for `value` and a nonempty list of
equivalent suffixes for `units`. `8 in`, `8.00-inches` and `8,0in` compare
equally. Numbers need a leading digit. Commas mean decimal points. Thousands
separators, scientific notation, ranges, fractions, conversions and currency
prefixes are outside the grammar. Do not list different scales as aliases.

Optional `labels` identify a nearby dimension. Write “width is 8 in”,
“width: 8 in” or “8 inches wide”. A named match takes precedence over a
single unlabelled fallback for that unit. Without a unique binding the result
is `AMBIGUOUS_QUANTITY`. Distinct dimensions sharing a unit need distinct
labels. Values are compared exactly with Decimal. A mismatch yields
`QUANTITY_MISMATCH`. When a card includes quantities, other numbers produce
`UNBOUND_NUMBER` for human review, including dates or model numbers.
A required quantity or state without a confirmed match yields `MISSING_VALUE`.

## Matching and review

Literal phrases are case insensitive, with flexible whitespace and word
boundaries on a single line. Within a list the longest matching phrase at a
position wins. Rules do not execute regular expressions supplied by the user.
Use specific phrases and avoid collisions such as stock “held” in event prose.

Common English negations immediately before a phrase, plus some forms like
“pad is not missing”, are recognized. Hedges such as “possibly” and direct
question marks can trigger `CHECK_CONTEXT`. Uncertain evidence triggers
`UNCERTAIN_FACT`. The optional top-level `review` list routes any occurrence
of those phrases to `REVIEW_PHRASE`. To flag otherwise uncovered nonblank
lines with `UNMATCHED_LINE`, set `review_unmatched` to true. This checks
coverage by line, not each clause. A blank draft always yields `EMPTY_DRAFT`.

All card and draft files are read into memory. Use ordinary local text files.
UTF-8 BOM and CRLF are supported. Keep meaningful phrases on one line.
