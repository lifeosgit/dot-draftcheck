# Review notes for 0.2.0

## Boundaries

The Python path decodes and validates a card, checks each draft independently
and returns findings. The command line handles files, presentation and exit
status. Sources are inert labels. There is no account, model, background job
or automatic publishing step. The optional standalone HTML file has its own
smaller JavaScript matcher. It shares the stock and defect vocabulary through
the checked-in export from the Python module. No remote scripts or fonts are
needed. Browser downloads happen only when the user chooses Save rule card.

A quick card is a one-way handoff to Python. It covers one required phrase,
one optional disclosure, explicit conflicts, review terms and stock rules.
Review the source descriptions in the saved card before reusing it.
The two matchers can differ on complex English negation, boundaries and
Unicode. Use the Python report for reproducible reviews. Neither tool checks
the underlying evidence or approves publication.

## Independent regression review

A separate AI reviewer exercised the local 0.1.0 Python baseline with
fictional inputs. All 20 stored reports matched. Five new probes exposed
false passes. The corresponding tests in tests/test_release.py were run
against the baseline and then against the corrected implementation.

| Probe | Expected after correction |
| --- | --- |
| Card with no rules | Input error |
| “It isn’t currently reserved.” when reserved | Status conflict |
| “Why not buy now?” when reserved | Manual review |
| “There is no longer a missing felt pad.” | Denial and missing disclosure |
| “−12 kg” or “more than 12 kg” for exactly 12 kg | Mismatch or review, no exact confirmation |

The release suite adds a sixth case for “free of defects”. It also checks
that “Do not buy.” and “12.0 kg” still work. This was a targeted software
review. It provides no general accuracy estimate or third-party certification.

## First use

1. Open DraftCheck.html offline. Check the prefilled example and select line 2.
2. Replace “All pads present” with “Missing felt pad”. Check again. One issue remains.
3. Remove “Buy now!” and recheck. Add “Handmade.” to try manual review.
4. Save a card and check the same text with Python. Clear the form to try a different item.

The browser test uses Node 22 and a local Google Chrome executable. Run it
as an unprivileged user from an empty temporary directory with absolute paths
to the test and HTML file. It creates fictional screenshots, a sample profile
and a JSON card there. The command is optional and outside the Python suite.

    node /path/to/kit/tools/browser-test.mjs /path/to/kit/DraftCheck.html

For a vocabulary change, run the following from the kit folder and review the diff.

    python tools/sync_ui.py
    python tools/sync_ui.py --check
