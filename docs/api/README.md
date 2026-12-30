# Publication Parser interfaces

[Package metadata](../../pyproject.toml) (distribution `obsidian-construction-from-text`, import package `src`) installs `publication-parser` at
[`src.cli:main`](../../src/cli.py). The import root is `src`, and
[`src.__version__`](../../src/__init__.py) supplies the distribution version.
The metadata declares Python `>=3.11` and includes a Python 3.11 classifier.
The [checkout pin](../../.python-version) is 3.15.2.
Project dependencies in [pyproject.toml](../../pyproject.toml) and [uv.lock](../../uv.lock) select different spaCy, NumPy, and
scikit-learn requirements below Python 3.14 and from Python 3.14 onward. See
the [offline walkthrough](../usage.md) for the documented runtimes and CLI
options. The CLI returns 0 when the pipeline returns true, or 1 when it returns
false. Argument parsing errors use argparse's exit behavior.

## Pipeline and parser

- [`src.main.process_publications(texts_dir, obsidian_dir, skip_topics=False, verbose=False, use_nlp_model=False)`](../../src/main.py)
  takes input and destination directory paths. Entity extraction uses rules by
  default. Set `use_nlp_model=True` (CLI `--use-nlp-model`) to try loading the
  spaCy model named by [`NLP_SETTINGS["spacy_model"]`](../../src/config.py).
  If the model is unavailable, the pipeline logs a warning and continues with
  rule-based entity extraction. The pipeline returns `False` if it parses no
  publications, the writer returns `False`, or the pipeline catches an exception.
  If topic fitting raises an exception, the pipeline logs it and continues
  without topics.
- [`src.parsers.MarkdownParser(config)`](../../src/parsers/markdown_parser.py)
  accepts a configuration dict, normally
  [`PARSER_SETTINGS`](../../src/config.py). `parse_file(filepath)` returns
  a dict with `metadata`, `sections`, and `vectors`, or `{}` for an
  unreadable or empty file. `parse_directory(directory)` recursively collects
  filenames ending in `.md` and returns a list of nonempty parse results.
  See the [input format](../formats.md#input-markdown) for the precise field
  conventions.

## Extraction

- [`src.extractors.EntityExtractor(config)`](../../src/extractors/entity_extractor.py)
  accepts an extraction settings dict. `extract_entities(content)` accepts
  one parsed publication and returns `metadata` and `entities`.
  `extract_entities_from_publications(publications)` takes a list of parsed
  publications and returns `all_entities` and `publication_entities`.
- [`src.extractors.TopicExtractor(config)`](../../src/extractors/topic_extractor.py)
  accepts the topic settings nested under `topic_extraction` in the extraction
  dict. Constructing it checks the installed NLTK resource paths and downloads
  any missing package.
  `extract_topics(publications)` takes a list of parsed publications and
  returns `topics` and `document_topics`. Fewer than two usable documents,
  empty input text, or a caught extraction failure yields empty lists.

## Vault writer

[`src.obsidian.ObsidianGenerator(config)`](../../src/obsidian/obsidian_generator.py)
accepts a dict of [vault settings](../../src/config.py), including
`obsidian_dir` for the destination. Call
`generate_knowledge_base(extraction_results)` with a dict containing
`parsed_publications`, `entity_extraction`, and `topic_extraction`. The
extraction values use the shapes above. The generator reads omitted results
as empty and writes the [documented vault files](../formats.md#vault-files-and-graph).

The writer returns `False` if its directory setup reports failure and
`True` after reaching the end of generation. Graph export errors can
propagate to direct callers. Individual Markdown write errors are logged by
[the file helper](../../src/utils/file_utils.py) and its Boolean results are
ignored by the writer. Use the [fixture verifier](../examples/verify_vault.py)
to check the generated example files.

The [programmatic example](../../examples/programmatic_usage.py) shows how the
components are composed. Its script entry point uses the repository's
`examples/subset` and `obsidian` directories. Use the
[synthetic walkthrough](../usage.md) for an isolated input and destination.
