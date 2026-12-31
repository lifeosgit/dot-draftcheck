# Reproduce a review without a network

Run from the extracted kit. All records are fictional. This exercise leaves
the supplied examples unchanged.

## 1. Inspect the evidence

Open [the card](examples/bookend.json). The inventory describes a single
bookend, inspection found a missing felt pad and its status is reserved.
The origin is unknown. Compare [the first draft](examples/bookend-bad.txt)
with that record before running the check.

```sh
python -m dot_draftcheck examples/bookend.json examples/bookend-bad.txt
```

Expect exit 1. Line 2 denies the defect. Line 3, column 11 begins an
invitation to buy. The final finding applies to the entire draft because
the missing pad was never mentioned.

## 2. Resolve both the contradiction and the omission

Read [the revision](examples/bookend-fixed.txt). It keeps the count, names
the missing part and removes the purchase invitation.

```sh
python -m dot_draftcheck examples/bookend.json examples/bookend-fixed.txt
```

Expect PASS and exit 0. To see a human review case, run the following.

```sh
python -m dot_draftcheck examples/bookend.json examples/cases/06-uncertain-origin/draft.txt
```

Expect REVIEW and exit 3. “Handmade” on line 4 has no supporting maker
record. Remove the claim or obtain evidence before revising the card.

## 3. Change the evidence, keep the text

Copy `examples/bookend.json` to `my-card.json` in the kit root. Change
`id` to `bookend-r2` and `availability` to `sold`. Save as UTF-8.

```sh
python -m dot_draftcheck --json my-card.json examples/bookend-fixed.txt
```

Expect FAIL with `STATUS_CONFLICT` at line 3, column 1. “Reserved” is now
out of date. Keep the original draft for your records. In a new copy,
replace “Reserved.” with “Sold.” and rerun using your new card and file.

## 4. Try the same engine on a workshop

```sh
python -m dot_draftcheck examples/workshop.json examples/workshop.txt
python -m dot_draftcheck examples/workshop.json examples/cases/13-closed-booking/draft.txt
```

The first passes. The second reports `BLOCKED_ACTION` on line 4 because
registration is closed. No stock vocabulary or channel setup was required.

## 5. Verify every saved result

```sh
python -m unittest discover -s tests -v
```

The suite compares each of the [20 reports](examples/cases/README.md)
with a fresh result, including locations and excerpts. To reproduce an
individual saved JSON array, install the included wheel, change into its
case folder, then run `python -m dot_draftcheck --json card.json draft.txt`.
Compare parsed JSON, since whitespace and Unicode escaping may differ.
