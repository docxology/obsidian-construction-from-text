# Render and validate the methods manuscript

Use an existing Publication Parser checkout and a separate, disposable
[Template checkout](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2).
The [pinned Template run guide](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/docs/RUN_GUIDE.md)
covers the prerequisites, including Pandoc, pandoc-crossref, and LaTeX.

Set `publication_checkout` and `template_checkout` to their absolute paths.
Run both command blocks in the same shell.
The commands bind the render to the committed Publication Parser revision and
put a physical detached checkout at
`projects/working/obsidian-construction-from-text` inside Template. The pinned
validator looks for the combined PDF under that project name.

```sh
set -eu
publication_checkout=/absolute/path/to/publication-parser
template_checkout=/absolute/path/to/disposable-template
template_pin=87704feae0a4490ef7dad9c931d268e8c30273c2
publication_rev="$(git -C "$publication_checkout" rev-parse HEAD)"
git -C "$template_checkout" switch --detach "$template_pin"

project_dir="$template_checkout/projects/working/obsidian-construction-from-text"
test ! -e "$project_dir"
test ! -L "$project_dir"
mkdir -p "$template_checkout/projects/working"
git clone --shared --no-checkout "$publication_checkout" "$project_dir"
git -C "$project_dir" sparse-checkout set --cone docs src
git -C "$project_dir" checkout --detach "$publication_rev"
```

The sparse checkout supplies the docs, parser, and packaging metadata. Use the
[single synthetic garden input](examples/garden/README.md) to generate the
fixture receipt in this physical project. Keep the parser environment, input
copy, and generated vault in a fresh scratch directory.

```sh
fixture_run="$(mktemp -d)"
parser_env="$fixture_run/parser-env"
uv venv --python 3.15.2 "$parser_env"
uv pip install --python "$parser_env/bin/python" "$project_dir"
mkdir "$fixture_run/input"
cp "$project_dir/docs/examples/garden/garden_inventory_2026.md" "$fixture_run/input/"
"$parser_env/bin/publication-parser" --texts_dir "$fixture_run/input" \
  --obsidian_dir "$fixture_run/vault" --skip_topics
"$parser_env/bin/python" "$project_dir/docs/examples/verify_vault.py" \
  "$fixture_run/vault" --receipt "$project_dir/output/fixture-summary.json"

cd "$template_checkout"
uv sync --locked --no-dev --python 3.14
uv run --no-sync python scripts/pipeline/stage_03_render.py \
  --project working/obsidian-construction-from-text --skip-manuscript-hydration
uv run --no-sync python scripts/pipeline/stage_04_validate.py \
  --project working/obsidian-construction-from-text
```

The verifier checks the fresh vault before writing `output/fixture-summary.json`.
Stage 03 reads the manuscript sources and configuration from the project slot.
Stage 04 validates the generated manuscript and writes its report. Inspect these
paths under `$project_dir`.

| Path | Contents |
| --- | --- |
| `output/fixture-summary.json` | Verified garden counts |
| `output/pdf/obsidian-construction-from-text_combined.pdf` | Combined PDF |
| `output/web/index.html` | Web manuscript |
| `output/reports/validation_report.json` | Validation results |
| `output/reports/rendered_provenance.json` | Render provenance |

Check the fixture table, citation, and section order in the PDF and web
manuscript.
