# Dot DraftCheck

**Catch a hidden defect or an outdated sales pitch before you publish.**
Check AI drafts against facts you provide. Everything runs offline.

[Download the browser checker](https://github.com/lifeosgit/dot-draftcheck/releases/download/v0.2.0/DraftCheck.html) · [Watch the 29-second demo](https://github.com/lifeosgit/dot-draftcheck/releases/download/v0.2.0/DraftCheck-demo.mp4) · [Full kit and checksums](https://github.com/lifeosgit/dot-draftcheck/releases/tag/v0.2.0)

## Try it without installing anything

Open the downloaded **DraftCheck.html** in a modern browser and choose
**Check draft**. No Python, signup or upload is needed. If your browser
shows the file as text, save the HTML file and open that local copy.

The example is a reserved bookend with a missing felt pad.

| Draft | What the reviewer sees |
| --- | --- |
| One bookend. All pads present. Reserved. Buy now! | A false condition claim, a missing disclosure and a purchase request. |
| One bookend. Missing felt pad. Reserved. | All three findings clear. The reviewer still decides whether to publish. |

![Offline checker with the three findings and their locations](docs/quick-check.png)

Click a line finding to select its words. Edit the text, then check again.
**Clear all** lets you try your own example. **Save rule card** exports the
rules to a JSON file for the Python edition. Copy any draft you want to keep
before closing the tab. Quick check only handles literal phrases, basic
negation and English stock rules. It does not import JSON.

## Choose an edition

| Use case | Start here |
| --- | --- |
| Quickly check a listing or a notice | Open DraftCheck.html. You can turn off the stock check. |
| Verify quantities, synonyms, evidence status or a custom policy | Run the Python checker below. |
| Compare several files or integrate with an editor | Use the Python API or the CLI with JSON output. |

A workshop with closed registration offers another example. An invitation
to “Register now” is flagged even if the venue and capacity are correct.
See the [workshop example](examples/cases/13-closed-booking/draft.txt).

## Python edition

Python 3.10+ · standard library at runtime · MIT

## Try it in a minute

Unzip the complete kit, open a terminal in the directory with this README and
run the following commands. Use `python3` or `py -3` if that is how you start
Python. No installation, account, model, server, key or network is needed.

```sh
python -m dot_draftcheck examples/bookend.json examples/bookend-bad.txt
python -m dot_draftcheck examples/bookend.json examples/bookend-fixed.txt
python -m unittest discover -s tests -v
```

The first command intentionally exits with code 1. The second exits with 0.

```text
examples/bookend-bad.txt [bookend-r1] FAIL (3 errors, 0 for review)
  2:1 error DEFECT_DENIED [base]  Expected 'missing felt pad'.
    All pads present.
  3:11 error BLOCKED_ACTION [@availability]  Action blocked while 'reserved'.
    Reserved. Buy now!
  document error MISSING_DEFECT [base]  Include 'missing felt pad' or an approved alias.
```

The buyer sees a false claim and an invitation to buy a reserved item. Removing
both still leaves a missing disclosure. The corrected draft explicitly says
that the felt pad is missing.

## Install the included wheel offline

Optional. In the extracted kit, with your preferred virtual environment active, run

```sh
python -m pip install --no-index --no-deps dist/dot_draftcheck-0.2.0-py3-none-any.whl
dot-draftcheck --version
dot-draftcheck --json examples/workshop.json examples/workshop.txt
```

After installation, you can run the command from any folder using paths to
your own files. The wheel contains the code and license. Keep the kit for
the editable examples, walkthrough and tests.

## Write a card

Start with a copy of [bookend.json](examples/bookend.json) for a listing or
[workshop.json](examples/workshop.json) for an event. A minimal card for an
instruction sheet looks like this.

```json
{
  "id": "export-guide-r1",
  "facts": [
    {
      "id": "format",
      "source": "Export menu checked in the release build",
      "status": "verified",
      "statement": "plain text",
      "aliases": ["UTF-8 text"],
      "contradicts": ["PDF only"],
      "required": true
    }
  ],
  "review_unmatched": true
}
```

Store the card as UTF-8 JSON and each draft as UTF-8 text. Use a new card ID
when the evidence changes. Keep the original if you need to reproduce a review.
Drafts, captions and alternative text are independent files. Use a narrower
card for a caption that need not repeat every disclosure. A single invocation
can check any number of drafts against the same card.

```sh
python -m dot_draftcheck --json examples/bookend.json examples/bookend-bad.txt examples/bookend-fixed.txt
python -m dot_draftcheck examples/bookend.json - < examples/bookend-fixed.txt
```

Use `-` once to read standard input. The redirection example uses a POSIX shell.
Reports go to standard output. Redirect only to a new file. Reports contain
verbatim excerpts, so handle them as privately as the original drafts.

## Read a result

| Exit | Meaning | Next action |
| --- | --- | --- |
| 0 | PASS. No configured check raised a finding. | Read the draft and check anything outside the card. |
| 1 | FAIL. At least one error, possibly reviews too. | Correct the draft or verify an updated source, then rerun. |
| 2 | Input or usage error. No batch report. | Check standard error, paths, encoding and card fields. |
| 3 | REVIEW. Only uncertain findings. | Ask a person to resolve the ambiguity. |

For valid batches, any FAIL takes priority over REVIEW. The JSON result is an
array in input order, including for one file. Each issue records the code,
severity, rule ID where applicable, message, one-based line and column, exact
match and full line. Positions count Unicode code points, including tabs as
one character. Document findings have null positions and excerpts. Every
report has `publication_authorized: false`. There is no publishing function.

## Use the Python API

```python
from pathlib import Path
from dot_draftcheck import check, loads

card = loads(Path("examples/workshop.json").read_text(encoding="utf-8"))
report = check(card, "North Hall. 12 seats.\nFully booked. Register now!", name="notice")
assert report["result"] == "FAIL"
assert report["issues"][0]["line"] == 2
```

`loads` rejects duplicate JSON keys. `check` validates the decoded card again
so callers can edit the dictionary. Invalid cards raise `CardError`, a
`ValueError` subclass. The functions never edit the card or draft.

## Coverage and limits

The checker uses explicit phrases, numeric comparisons and a few English
context rules. It cannot establish truth, inspect a photograph, verify source
records, interpret every negation, infer arbitrary contradictions or approve
publication. A draft can pass with unsupported claims if the card does not
cover them. Quotation, historical statements, new wording and ambiguous unit
symbols need human review. Keep drafts short and cards specific. No markup
is rendered. Content inside comments or quoted text is checked like other text.

[Card reference](CARD.md) · [Walkthrough](WALKTHROUGH.md) ·
[20 fictional cases](examples/cases/README.md) · [Contributing](CONTRIBUTING.md)

## Origin and license

This standalone implementation generalizes the training checks in
[tools/treasures.py](https://github.com/lifeosgit/publication-factory/blob/main/tools/treasures.py)
from publication-factory, reviewed at Git blob `5bda642fd20dace665e8a3e84c4645828bc02dd6`.
It retains evidence IDs, required disclosures, status checks and a read-only
decision. Item packs, artwork, channels and placement plans are outside the
plain-text input format. There is no dependency on the original project.
See [LICENSE](LICENSE) for the MIT terms and attribution.

## About this release

[Dot Ecosystem](https://github.com/lifeosgit/publication-factory/blob/main/PORTFOLIO.md) ·
[Product record](product.json) · [Review and limits](docs/REVIEW.md) ·
[Changes and upgrades](CHANGELOG.md) · [Sensitive reports](SECURITY.md)

[Report a problem](https://github.com/lifeosgit/dot-draftcheck/issues) with fictional
data, the edition you tried and what you expected to see.
