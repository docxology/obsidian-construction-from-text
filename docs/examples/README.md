# Publication Parser examples

The [Garden Inventory](garden/garden_inventory_2026.md) is the synthetic input for the [offline walkthrough](../usage.md#setup-and-offline-walkthrough). It exercises the parser with an `overview` section, an `inventory` subsection, and the vector `M1.1`. Run the walkthrough from the repository root with a fresh vault destination.

The [vault verifier](verify_vault.py) checks the generated publication note, entity notes, and graph. The walkthrough writes a receipt at `output/fixture-summary.json` for the [worked example in the methods manuscript](../manuscript/02_example.md).

The CLI reads Markdown recursively. The [walkthrough](../usage.md) stages
only Garden Inventory in a separate input directory, so the fixture guides
stay outside the parser input.
