# Publication Parser documentation

- [Setup and offline walkthrough](usage.md) explains the installed command, options, and output checks.
- [Python and command interfaces](api/README.md) maps the parser, extractors, and vault generator.
- [Markdown and vault format](formats.md) describes supported structure, extracted relationships, and configuration.
- [Garden fixture and verifier](examples/README.md) identifies the synthetic input and explains how its output is checked.
- [Methods manuscript](manuscript/README.md) explains the pipeline with a synthetic example.
- [Render and validation](rendering.md) records the pinned Template commands.
- [Backlog](backlog.md) retains known behavior gaps. The [archive index](archive/README.md) points to the prior layout audit.

The [programmatic example](../examples/programmatic_usage.py) shows direct use of the parser components. `texts/` contains retained input texts; the generated vault output is reproducible by the walkthrough and is not tracked in Git. Write to a fresh destination (the default `obsidian/` directory is git-ignored).
