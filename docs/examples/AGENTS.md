# Example maintenance

Keep contributor guides beside `garden/` because the [Markdown parser](../../src/parsers/markdown_parser.py) reads every `.md` file under that input directory. The [Garden Inventory](garden/garden_inventory_2026.md) is the single input to the [offline walkthrough](../usage.md#setup-and-offline-walkthrough).

When changing the fixture, run the walkthrough with a fresh destination and check the [vault verifier](verify_vault.py) and [worked manuscript example](../manuscript/02_example.md) against the resulting receipt.
