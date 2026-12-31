# Changes

## 0.2.0 · First public release

- Open DraftCheck.html for a quick check in a local browser. Save a card for the full Python checker.
- Reject empty rule sets. Previously the reserved internal status ID allowed an empty card to pass.
- Recognize more English denials and stock negations. Flag rhetorical purchase requests for review.
- Preserve the Unicode minus sign in evidence. Common numeric bounds such as “more than 12 kg” do not confirm an exact weight.
- Add six regression tests and keep the twenty complete example reports unchanged.

Keep a copy of any custom 0.1.0 cards. Reuse their schema, supply a real rule
if a card was empty and recheck previous drafts. To revert locally, close the
browser file and use the previous kit or reinstall its wheel in a separate
environment. Previous versions can miss the cases above.

## 0.1.0 · Local prototype

Introduced the Python API, command line, fact cards and twenty fictional cases.
