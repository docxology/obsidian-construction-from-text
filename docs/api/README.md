# Publication Parser interfaces

The [installed command](../../setup.py) is `publication-parser`. See the
[offline walkthrough](../usage.md) for options, exit codes, and a fixture check.
The package's Python import root is `src`.

| Interface | Contract |
| --- | --- |
| [`src.main.process_publications`](../../src/main.py) | Parse a directory, extract candidate entities, optionally fit topics, and write the vault. It accepts input and output directories, `skip_topics`, and `verbose`, and returns a success flag. |
| [`src.parsers.MarkdownParser`](../../src/parsers/markdown_parser.py) | `parse_file(filepath)` reads a single Markdown file into `metadata`, `sections`, and `vectors`. `parse_directory(directory)` recursively collects parsed `.md` files, skipping empty parse results. |
| [`src.extractors.EntityExtractor`](../../src/extractors/entity_extractor.py) | `extract_entities` handles one parsed publication, and `extract_entities_from_publications` combines candidate names and occurrences across parsed publications. |
| [`src.extractors.TopicExtractor`](../../src/extractors/topic_extractor.py) | `extract_topics(publications)` is the optional corpus topic-fitting step. See the [configuration defaults](../../src/config.py) and [usage requirements](../usage.md). |
| [`src.obsidian.ObsidianGenerator`](../../src/obsidian/obsidian_generator.py) | `generate_knowledge_base(extraction_results)` takes parsed publications and the entity and topic results. It writes notes, an index, and typed graph data under the configured destination and returns a success flag. |

The [programmatic example](../../examples/programmatic_usage.py) shows the
component input shapes. [The format guide](../formats.md) describes note and
graph identities, including when multiple input filenames share a note.
