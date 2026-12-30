# AGENTS.md — obsidian-construction-from-text

Guidance for agents working in this repository.

## What this repository is

The installed `publication-parser` command converts structured publication Markdown into publication notes, candidate entity pages, optional topic pages, and a JSON graph. Use the [documentation index](docs/README.md) for current setup and verification.

## Layout

| Path | Role |
|---|---|
| `src/` | The parser package |
| `process_publications.py` | Batch driver over a set of publications |
| `texts/` | Input texts |
| `obsidian/` | Default vault output, ignored by Git |
| `examples/` | Worked examples |
| `docs/` | Documentation |
| [`pyproject.toml`](pyproject.toml) | Declares Python `>=3.11`, runtime dependencies, and the `publication-parser` entry point (`src.cli:main`) |
| [`uv.lock`](uv.lock) | Locks dependency versions for the checkout |

## Commands

Run the [setup and synthetic walkthrough](docs/usage.md). The compatibility wrapper attempts NLTK resource downloads. The installed entry point lets the documented fixture run offline after installation.

## Working here

- Keep secrets out of tracked files. Never force-push, move tags, bypass
  failing checks, or hand-edit generated artifacts.
- [`.gitignore`](.gitignore) excludes the generated `obsidian/` vault. To change
  its contents, edit the parser or input texts and regenerate in a fresh
  destination with `--obsidian_dir`. Keep local vault output out of commits.
- Use the pinned Python 3.15.2 checkout runtime. Python 3.14.10 and 3.11 are also available for installed checks.
- The existing unit checks are under `src/tests`. Use the documented fixture to check the shipped CLI and inspect the generated notes and graph.

- Structure drives the note graph. A change to how sections are detected changes the shape of
  every generated vault, so treat that code as the sensitive part of the project.
