# Markdown and vault format

## Input Markdown

The [garden fixture](examples/garden/garden_inventory_2026.md) demonstrates
the text format. [Filename metadata](../src/utils/file_utils.py) always
includes the input path, filename, and stem. With at least three
underscore-delimited stem segments, the last is stored as the year, the
preceding one as the title, and the earlier segments as author text.
[`MarkdownParser.parse_file`](../src/parsers/markdown_parser.py) reads a
first-line H1 as the display title and captures an optional
`__Paper Type:__` value. Use the H1 for a multiword display title.

The [default configuration](../src/config.py) recognizes ATX levels 2–4.
[Section scanning](../src/utils/text_utils.py) allows up to three leading
spaces followed by the configured marker and a space or tab. The body
starts after the heading and extends to the next recognized heading or the
end of the file. The stored title drops surrounding asterisks. The same
module reads configured vector markers such as `**Vector ID:** M1.1` and
`**Vector Type:** Overview` within a section. The parser adds the section
title, level, and body to each extracted vector. These rules match text
patterns and cover a subset of Markdown.

## Vault files and graph

The [generator](../src/obsidian/obsidian_generator.py) names each
`Publications/` note and publication graph node using a
[slug of the input filename stem](../src/utils/text_utils.py). The slug
removes ASCII punctuation, lowercases the stem, and joins
whitespace-separated parts with hyphens. When multiple parsed inputs share a
slug, their writes address the same note and graph node. The index counts
parsed inputs. The [Markdown file writer](../src/utils/file_utils.py) opens
existing target files for writing. The generator leaves files with unused
names in a reused destination, so use a fresh directory to inspect a single
run.

The generator also writes candidate `Entities/` notes, optional topic
notes, `index.md`, and `graph_data.json`. It creates the `Topics/` directory
even with `--skip_topics`. In the fresh [garden fixture](examples/garden/README.md)
run, that option leaves the directory without topic notes.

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

The parser records sections in source order and visits files in directory
traversal order. The exporter writes UTF-8 JSON with Python's default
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

[Configuration defaults](../src/config.py) define recognized markers, folder
names, entity exclusions, and topic fitting parameters. The
[CLI pipeline](../src/main.py) passes `EXTRACTION_SETTINGS` to the entity
extractor, so the default uses its rule-based path. Direct callers can pass
the optional `spacy_model` and `nltk_packages` keys declared in
`NLP_SETTINGS`. The [entity extractor](../src/extractors/entity_extractor.py)
logs a model-load failure and keeps the rule-based path available. On a
successful extraction it applies the phrase rules and, if a spaCy model is
loaded, adds detected entities whose labels appear in `entity_types`.
Exceptions during model inference can propagate to direct callers. Topic
fitting uses the `topic_extraction` settings independently. The CLI's
`--skip_topics` flag bypasses that step.
