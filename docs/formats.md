# Markdown and vault format

The [garden fixture](examples/garden/garden_inventory_2026.md) demonstrates the text format. A first-line H1 provides a display title. The filename parser treats the final underscore-delimited segment as the year, the preceding segment as the title, and earlier segments as author text when the expected filename parts exist. Use the H1 for a multiword display title. The optional `__Paper Type:__` line supplies the paper type.

The parser recognizes ATX markers at levels 2–4 at the start of a line, with up to three leading spaces. Section scans start on the line after the heading, whether the title is plain or wrapped in asterisks. The parser looks for markers such as `**Vector ID:** M1.1` and `**Vector Type:** Overview` in the body. The publication note summarizes these sections and vectors. The parser uses pattern matching and its heading and metadata rules are narrower than a full Markdown parser.

The generator names each `Publications/` note and publication graph node
using a [slug of the input filename stem](../src/utils/text_utils.py).
The slug removes ASCII punctuation, lowercases the stem, and joins
whitespace-separated parts with hyphens. When multiple parsed inputs share a
slug, their writes address the same note and graph node. The index counts
parsed inputs. The retained vault illustrates the distinction with 240 inputs
and 239 distinct publication note and node identities.

The generator also writes candidate `Entities/` notes, optional `Topics/`
notes, `index.md`, and `graph_data.json`. The graph object has `nodes` and
`edges` lists. Nodes have `id`, `type`, and `name`. Directed edges have
`source`, `target`, `type`, and numeric `weight`. A `contains` edge records
a detected textual association. Candidate names and links can copy text from
their input.

[Configuration defaults](../src/config.py) define recognized markers, folder names, exclusions, and topic extraction parameters. The standard CLI passes extraction settings without the optional NLP resource settings. Configuration for an explicit programmatic NLP path is separate from the default CLI.
