# Contributing to Dot DraftCheck

Keep the checker usable with a standard Python installation, plain files and
no external services. Use fictional examples. Do not include real drafts,
private records, network calls, account details or secrets in a contribution.

## Start locally

Use Python 3.10 or later. Run `python -m unittest discover -s tests -v`
from the source root. The tests require only the standard library.
Use `python -m dot_draftcheck --help` to check the command interface.

## Change a rule

1. Write a small counterexample and a nearby valid case. Record the
   expected code, line and column before changing the implementation.
2. Add a focused behavioral test to `tests/test_checks.py`. Confirm that it
   catches the regression, then make the smallest change that fixes it.
3. Keep input validation in `card.py`, analysis in `engine.py` and printing
   and exit codes in `cli.py`. Keep rule text literal. When context is
   uncertain, route the finding to a human.
4. If a report changes intentionally, inspect the old and new JSON field by
   field. Edit only the reviewed expectations in `examples/cases`. Keep the
   index, example count and test expectations in sync. Do not automatically
   accept fresh engine output as a correct answer.
5. Run the full suite again. Check a good draft, a failing draft, a review
   case and a malformed input through the CLI. Update the card reference if
   the schema or vocabulary changed.

## Build a wheel

The prebuilt wheel avoids build tools for end users. To rebuild offline,
prepare a build environment with pip, setuptools 77+ and wheel already
installed. From a clean copy of the source root, run

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir wheels .
```

Install the resulting wheel with `--no-index --no-deps` in a clean virtual
environment. From outside the source tree, verify `dot-draftcheck --version`,
run a sample by absolute path and repeat the suite with `python -m unittest
discover -s /path/to/kit/tests -v`. Check that the installed module path
points into that environment. Retain the MIT license in redistributions.
