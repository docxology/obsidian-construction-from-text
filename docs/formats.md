# Markdown and vault format

## Input Markdown

The [garden fixture](examples/garden/garden_inventory_2026.md) demonstrates
the text format. [Filename metadata](../src/utils/file_utils.py) always
includes the input path, filename, and stem. With at least three
underscore-delimited stem segments, the last is stored as the year, the
preceding one as the title, and the earlier segments as author text.
[`MarkdownParser.parse_file`](../src/parsers/markdown_parser.py) reads a
first-line H1 as the display title and captures an optional
`__Paper Type:__` value. **Multiword-title convention:** the single
underscore-delimited title segment is a compact slug using hyphens between
words (for example `de_nicola_graphene-based-materials_2020.md`); the complete
multiword display title comes from the first-line H1. This keeps author, title,
and year segments unambiguous without adding new delimiters.

The [default configuration](../src/config.py) recognizes ATX levels 2–4.
[Section scanning](../src/utils/text_utils.py) allows up to three leading
spaces followed by the configured marker and a space or tab. The body
starts after the heading and extends to the next recognized heading or the
end of the file. The stored title drops surrounding asterisks.

The [vector scanner](../src/utils/text_utils.py) looks for the configured
markers within each section. The default ID pattern captures an uppercase
ASCII letter followed by digits and optional dot-separated digit groups,
as in `**Vector ID:** M1.1`. The type pattern captures ASCII letters, as
in `**Vector Type:** Overview`. The parser stores `vector_types` from
the configuration. The matching expressions determine which text is captured.
A vector can carry an ID, a type, or text following `Content:`. For
`Content:`, the scanner checks the following truncation labels in the order shown and stops at
the first label it finds. The labels are `CT-GIN Mapping:`, `Implicit/Explicit:`,
`Score:`, and `Table:`. The parser adds the section title, level, and body
to each extracted vector. These patterns cover a subset of Markdown.

## Vault files and graph

The [generator](../src/obsidian/obsidian_generator.py) names each
`Publications/` note and publication graph node using a
[slug of the input filename stem](../src/utils/text_utils.py). The slug
removes ASCII punctuation, lowercases the stem, and joins
whitespace-separated parts with hyphens. When multiple parsed inputs produce
the same slug, the generator reports the colliding input paths and fails
before writing notes or graph data, so one publication cannot silently
overwrite another. The index counts parsed inputs. The
[Markdown file writer](../src/utils/file_utils.py) opens
existing target files for writing. The generator leaves files with unused
names in a reused destination, so use a fresh directory to inspect a single
run.

The [default vault settings](../src/config.py) name `Publications/`,
`Entities/`, `Topics/`, and `index.md`. The generator writes UTF-8
Markdown using these layouts.

| File | Rendered content |
| --- | --- |
| `Publications/<slug>.md` | The display title, then Author, Year, Paper Type, and Filename. It lists entity and topic links when present, followed by section titles and heading levels and a list of vector IDs and types. |
| `Entities/<slug>.md` | The candidate name and a publication-count overview. Each publication entry can show up to three section occurrences and three vector occurrences. |
| `Topics/<slug>.md` | The topic name, description, top terms, and publication links with relevance weights. |
| `index.md` | Publication, entity, and topic counts, links to up to 20 top entities and 20 recent publications, and a topic list. |

Entity and topic note filenames use slugs of their names. The publication
title falls back from the H1 display title to the parsed filename title,
then to the filename stem and `Unknown` if those fields are absent. The
other four publication metadata fields use `Unknown` when absent. The
generator matches publication records to entity and topic results by the
original filename stem and keeps the first result for each stem.

The generator creates the `Topics/` directory even with `--skip_topics`.
In the fresh [garden fixture](examples/garden/README.md) run, that option
leaves the directory without topic notes.

The graph object contains the `nodes` and `edges` lists and carries no
schema-version field. Nodes have `id`, `type`, and `name`. The node ID uses
the prefix `publication:`, `entity:`, or `topic:` followed by the slug.
Directed edges have `source`, `target`, `type`, and `weight`. The normal
pipeline produces numeric weights. This synthetic example shows the fields.

```json
{
  "nodes": [
    {"id": "publication:sample", "type": "publication", "name": "Sample"},
    {"id": "entity:garden", "type": "entity", "name": "Garden"}
  ],
  "edges": [
    {"source": "publication:sample", "target": "entity:garden", "type": "contains", "weight": 1.0},
    {"source": "entity:garden", "target": "publication:sample", "type": "referenced_in", "weight": 1.0}
  ]
}
```

| Source | Target | Edge type | Weight |
| --- | --- | --- | --- |
| Publication | Entity | `contains` | `1.0` |
| Entity | Publication | `referenced_in` | `1.0` |
| Publication | Topic | `related_to` | Topic assignment weight, or `0` if missing |
| Topic | Publication | `contained_in` | Topic assignment weight, or `0` if missing |

These edges record detected textual associations or topic assignments.
The [link helper](../src/utils/text_utils.py) inserts the supplied target
and label into `[[target|label]]` without escaping them. Candidate names
and link labels can copy text from their input.

The parser records sections in source order and visits files in sorted path order. The exporter writes UTF-8 JSON with Python's default
`json.dump` string escaping, including escapes for non-ASCII characters.
Markdown wikilinks use the literal interpolation described above. The graph
exporter follows NetworkX iteration order without sorting the node or edge
lists. It uses `unknown` for a missing node or edge type, the node ID for a
missing node name, and
`1.0` for a missing edge weight. The index sorts its entity list by total
occurrences, topics by weight, and recent publications by the stored year
text, all descending.

[Direct writer calls](api/README.md#vault-writer) get empty defaults for
omitted extraction results. The writer reads entity and topic results as
mappings with `.get()`, so an explicit `None` in either field can raise
`AttributeError`. Graph export passes supplied weights to the JSON
encoder without coercion. A value the encoder cannot serialize can raise
`TypeError` after other files have already been written.

## Extraction settings

The [CLI pipeline](../src/main.py) passes
[`EXTRACTION_SETTINGS`](../src/config.py) to the entity extractor, so the
standard command uses the [phrase rules](../src/utils/text_utils.py). The
minimum entity length defaults to two characters. Exclusion comparisons
ignore case. A `common_words` entry excludes a standalone candidate and
prevents the word from serving as a capitalized name component of a phrase.
The phrase pattern still allows the connectors `of` and `of the`. A
`stop_phrases` entry excludes an exact single-word match and any multiword
candidate containing that phrase.

Direct callers can supply the optional `spacy_model` and `nltk_packages`
keys shown in `NLP_SETTINGS`. The
[entity extractor](../src/extractors/entity_extractor.py) logs a model-load
failure and keeps the rule-based path available. On successful extraction,
it applies the phrase rules and adds detections with labels in
`entity_types` when a spaCy model is loaded. Exceptions during model
inference can propagate to direct callers.

The [topic extractor](../src/extractors/topic_extractor.py) reads the
separate `topic_extraction` mapping. For TF-IDF, `min_df` defaults to
`0.01` and `max_df` to `0.95`. The NMF model uses up to `n_components`
topics (default `10`), clamped to the number of documents and features,
and a fixed random seed of `1`. The `n_top_words` setting defaults to `20`
terms per topic. Construction checks `tokenizers/punkt_tab`,
`corpora/stopwords`, and `corpora/wordnet`, and downloads only missing
resources. If NLTK initialization fails, TF-IDF uses its
default tokenizer and English stop words. If the custom tokenizer raises
after successful initialization, it logs a warning, splits the input on
whitespace, lowercases the tokens, and keeps those longer than two
characters. Fewer than two usable documents, no usable text, or a fitting
failure logs a warning and returns empty `topics` and
`document_topics` lists. The CLI's `--skip_topics` flag bypasses topic
extractor construction and fitting.
