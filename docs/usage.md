# Setup and offline walkthrough

Install the repository from its root. The checkout selects CPython 3.15.2. Python 3.14.10 uses the same spaCy 3.8.18, NumPy 2.5.5, and scikit-learn 1.9.1 pins. Python 3.11 keeps spaCy 3.5.3, NumPy 1.x, and scikit-learn 1.5.0.

```sh
uv sync --locked --extra dev
uv run --no-sync publication-parser --help
```

The pinned environment is declared in [`pyproject.toml`](../pyproject.toml) and
[`uv.lock`](../uv.lock). The distribution name is
`obsidian-construction-from-text`, the import package is `src` (for example
`src.cli:main`), and the installed console command remains
`publication-parser`.

The runtime and NLP dependencies (with Python 3.11 vs 3.14+ marker pins) live
in `[project].dependencies`; the development toolchain (`pytest`, `black`,
`isort`, `flake8`) lives in the `dev` optional dependency extra. Install it with
`uv sync --locked --extra dev`. Build source/wheel artifacts with
`uv build --sdist` and `uv build --wheel dist/*.tar.gz`.

The package installs `publication-parser` at [`src.cli:main`](../src/cli.py)
and lists **Publication Parser Team** in its author field. For the software
citation, [CITATION.cff](../CITATION.cff) names **Daniel Ari Friedman**.
The [manuscript configuration](manuscript/config.yaml) sets the byline to
**Publication Parser project**. The repository includes the [MIT license](../LICENSE).

The [standard CLI](api/README.md#publication-parser-interfaces) uses the
[entity extractor](../src/extractors/entity_extractor.py) to find capitalized
candidate phrases within a paragraph, including names joined by “of” or
“of the”. It preserves uppercase abbreviations and groups casing variants
under one vault note. The default CLI path stays offline rule-based; pass
`--use-nlp-model` to attempt loading the configured spaCy model
(`NLP_SETTINGS["spacy_model"]`), with an explicit fallback notice when the
model is unavailable. The filename convention uses one underscore-delimited
slug segment for the title (hyphenate multiword title slugs); use a first-line
H1 for the display title.

Use `--skip_topics` to run the [one-file garden example](examples/garden/README.md)
offline after installation. With topic fitting enabled, the
[topic extractor](../src/extractors/topic_extractor.py) can attempt to obtain
missing NLTK resources. The topic model uses a collection of publications.

The commands copy the garden fixture into `$vault_run/input` and direct all
vault output to `$vault_run/vault`. Both paths are fresh. The command leaves
the default `obsidian/` directory untouched.

```sh
vault_run="$(mktemp -d)"
mkdir "$vault_run/input"
cp docs/examples/garden/garden_inventory_2026.md "$vault_run/input/"
publication-parser --texts_dir "$vault_run/input" --obsidian_dir "$vault_run/vault" --skip_topics
python docs/examples/verify_vault.py "$vault_run/vault" --receipt output/fixture-summary.json
```

Read the publication note in `Publications/` or begin at `index.md` in Obsidian.
The [fixture verifier](examples/verify_vault.py) checks the publication note,
both fixture section names, vector `M1.1`, and links from the publication to the
Community Garden and Seed Library candidates in `graph_data.json`. The
receipt at `output/fixture-summary.json` records this garden run's one
publication, 12 candidate entity notes, 13 graph nodes, and 24 edges.

See the [CLI implementation](../src/main.py) for options and return codes.

| Option | Behavior |
|---|---|
| `--texts_dir` | Recursively reads files ending in `.md`; defaults to `texts` relative to the current directory. |
| `--obsidian_dir` | Destination for generated notes and graph data; defaults to `obsidian` relative to the current directory. |
| `--skip_topics` | Skips optional topic fitting and still produces entity notes. |
| `--verbose` | Enables debug logging. |
| `--use-nlp-model` | Attempts to load the configured spaCy model; when unavailable logs a clear fallback notice and keeps rule-based extraction. Offline default remains unchanged when omitted. |

The command returns status 1 if it finds no parseable publications or reports
a generation failure. It also returns status 1 before writing when two inputs
resolve to the same publication slug, and names the colliding paths. It
prepares the destination before parsing, so an empty input can leave a newly
created empty directory. Existing files with matching output names can be
overwritten. Stale files can remain in a reused destination.

Run the Markdown parser checks with `uv run --no-sync python -m unittest src.tests.test_markdown_parser -v`. Run the full unit suite with `uv run --no-sync python -m unittest discover -s src/tests`.

The [entity extractor checks](../src/tests/test_entity_extractor.py) cover
candidate phrase boundaries, acronym spelling, and occurrences across
publications.
