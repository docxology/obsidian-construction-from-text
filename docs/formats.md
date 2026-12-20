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
parsed inputs.

The generator also writes candidate `Entities/` notes, optional `Topics/`
notes, `index.md`, and `graph_data.json`. The graph object has `nodes` and
`edges` lists. Nodes have `id`, `type`, and `name`. Directed edges have
`source`, `target`, `type`, and numeric `weight`, which defaults to
`1.0` when the relation has no explicit weight. A `contains` edge records
a detected textual association. Candidate names and links can copy text from
their input.

[Configuration defaults](../src/config.py) define recognized markers, folder
names, entity exclusions, and topic fitting parameters. The
[CLI pipeline](../src/main.py) passes `EXTRACTION_SETTINGS` to the entity
extractor. The separately declared `NLP_SETTINGS` are available to a direct
caller; [`EntityExtractor(config)`](../src/extractors/entity_extractor.py)
recognizes optional `spacy_model` and `nltk_packages` keys.
