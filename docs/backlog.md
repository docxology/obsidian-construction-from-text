# Publication Parser backlog

## Open

None.

## Resolved 2026-12-26

- [x] **WFZ-002 — Expose the configured NLP model.** The standard CLI uses
  offline capitalization rules. Add an explicit option to use the spaCy
  model in [NLP settings](../src/config.py) while preserving offline use.
  Check that selecting the option attempts to load the configured model
  and reports the rule-based fallback if the model is unavailable.
- [x] **WFZ-005 — Define a filename convention for multiword titles.**
  The [current format](formats.md) assigns one underscore-delimited
  segment to the title and provides a first-line heading for the display
  title. Define a compatible convention that distinguishes multiword
  titles from author segments in filenames.

## Verified

- [x] **WFZ-001 — Installed command.** The installed `publication-parser`
  command displays help, generates the synthetic vault, and returns
  status 1 for an empty input directory.
- [x] **WFZ-003 — Handle emphasized section headings.** The
  [parser checks](../src/tests/test_markdown_parser.py) confirm that plain and
  bold level 2–4 headings produce the same section bodies and vector metadata.
- [x] **WFZ-004 — Supported runtime and test command.** The
  [walkthrough](usage.md) documents Python 3.11 and the unit test command.
  A rerun at [revision `d5296a9`](https://github.com/docxology/obsidian-construction-from-text/commit/d5296a9fa088468e808d8918f4b3f15eb06ab4e5)
  passed its seven tests on CPython 3.11.18. The later
  [interface and render revision `5463032`](https://github.com/docxology/obsidian-construction-from-text/commit/5463032258d474672dd55cb892cf2352a137f1a5)
  passed its nine tests on CPython 3.15.2.
- [x] **Offline phrase extraction.** The [garden example](manuscript/02_example.md)
  verifies the two named candidate links and records the measured output.
  At [revision `2090d57`](https://github.com/docxology/obsidian-construction-from-text/commit/2090d5731296b0ccbc538d6e35161260583eb203),
  runs on the same staged garden input with `PYTHONHASHSEED=11` and
  `PYTHONHASHSEED=97` produced byte-identical vaults and fixture receipts.
