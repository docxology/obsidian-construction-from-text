# Publication Parser documentation

Route setup and verification through the [offline walkthrough](usage.md).
Use the checkout’s pinned Python 3.15.2 and the dependencies in [pyproject.toml](../pyproject.toml) and [uv.lock](../uv.lock)
when checking parser examples. Run the installed `publication-parser`
command on the [garden fixture](examples/garden/garden_inventory_2026.md)
and use [verify_vault.py](examples/verify_vault.py) to check the notes and JSON
graph in a fresh destination.

Keep CLI behavior and vault layout in [usage](usage.md) and [formats](formats.md).
The [backlog](backlog.md) tracks parser gaps. Scope documentation checks to the
docs, fixture, and relevant parser files.
