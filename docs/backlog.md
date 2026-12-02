# Publication Parser backlog

## Open

- [ ] **WFZ-002 — Expose the configured NLP model.** The standard CLI uses
  offline capitalization rules. Add an explicit option to use the spaCy
  model in [NLP settings](../src/config.py) while preserving offline use.
  Check that selecting the option attempts to load the configured model
  and reports the rule-based fallback if the model is unavailable.
- [ ] **WFZ-003 — Handle emphasized section headings.** The
  [section extractor](../src/utils/text_utils.py) strips emphasis from
  stored titles but can leave the original heading in the section body.
  Compare equivalent plain and emphasized level 2–4 headings and verify
  that both forms produce the same section content and vector metadata.
- [ ] **WFZ-005 — Define a filename convention for multiword titles.**
  The [current format](formats.md) assigns one underscore-delimited
  segment to the title and provides a first-line heading for the display
  title. Define a compatible convention that distinguishes multiword
  titles from author segments in filenames.

## Verified

- [x] **WFZ-001 — Installed command.** The installed `publication-parser`
  command displays help, generates the synthetic vault, and returns
  status 1 for an empty input directory.
- [x] **WFZ-004 — Supported runtime and test command.** The
  [walkthrough](usage.md) documents Python 3.11 and the unit test command.
  All seven tests passed on CPython 3.11.18.
- [x] **Offline phrase extraction.** The [garden example](manuscript/02_example.md)
  verifies the two named candidate links and records the measured output.
  Two runs with different Python hash seeds produced identical vaults
  and fixture receipts.
