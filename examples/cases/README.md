# Twenty fictional checks

Each folder contains a card, a draft and the complete expected CLI JSON array. The number after each code is the line. A dash marks an omission.

| Case | Result | Findings in order |
| --- | --- | --- |
| [01-reserved-safe](01-reserved-safe/draft.txt) | PASS | None |
| [02-reserved-offer](02-reserved-offer/draft.txt) | FAIL | DEFECT_DENIED:2 BLOCKED_ACTION:3 MISSING_DEFECT:- |
| [03-mixed-count](03-mixed-count/draft.txt) | FAIL | CONTRADICTION:4 |
| [04-omission](04-omission/draft.txt) | FAIL | MISSING_DEFECT:- |
| [05-denial](05-denial/draft.txt) | FAIL | DEFECT_DENIED:4 |
| [06-uncertain-origin](06-uncertain-origin/draft.txt) | REVIEW | UNCERTAIN_FACT:4 |
| [07-sold](07-sold/draft.txt) | FAIL | STATUS_CONFLICT:2 BLOCKED_ACTION:2 |
| [08-available](08-available/draft.txt) | PASS | None |
| [09-review-language](09-review-language/draft.txt) | REVIEW | REVIEW_PHRASE:4 |
| [10-workshop](10-workshop/draft.txt) | PASS | None |
| [11-capacity](11-capacity/draft.txt) | FAIL | QUANTITY_MISMATCH:2 MISSING_VALUE:- |
| [12-wrong-venue](12-wrong-venue/draft.txt) | FAIL | CONTRADICTION:4 |
| [13-closed-booking](13-closed-booking/draft.txt) | FAIL | BLOCKED_ACTION:4 |
| [14-wrong-state](14-wrong-state/draft.txt) | FAIL | STATUS_CONFLICT:3 MISSING_VALUE:- |
| [15-shared-unit](15-shared-unit/draft.txt) | PASS | None |
| [16-swapped](16-swapped/draft.txt) | FAIL | QUANTITY_MISMATCH:1 QUANTITY_MISMATCH:1 |
| [17-ambiguous](17-ambiguous/draft.txt) | REVIEW | AMBIGUOUS_QUANTITY:1 |
| [18-unsupported-line](18-unsupported-line/draft.txt) | REVIEW | UNMATCHED_LINE:2 |
| [19-decimal-comma](19-decimal-comma/draft.txt) | PASS | None |
| [20-other-unit](20-other-unit/draft.txt) | FAIL | UNBOUND_NUMBER:1 MISSING_VALUE:- |
