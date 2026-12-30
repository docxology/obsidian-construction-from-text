"""Repository-standard sanity tests for compliance-obsidian-construction-from-text."""

import ast
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_required_docs_exist() -> None:
    for rel in (
        "docs/README.md",
        "docs/repository-standard.md",
        "docs/documentation-index.md",
        "docs/verification.md",
        "docs/manuscript/config.yaml",
        "docs/manuscript/references.bib",
        "docs/api/README.md",
    ):
        assert (ROOT / rel).is_file(), rel


def test_manuscript_sections_exist() -> None:
    text = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert "files:" in text


def test_documented_pipeline_parameters_match_source() -> None:
    module = ast.parse((ROOT / "src/main.py").read_text(encoding="utf-8"))
    pipeline = next(
        node
        for node in module.body
        if isinstance(node, ast.FunctionDef) and node.name == "process_publications"
    )
    for arg in pipeline.args.args:
        arg.annotation = None
    guide = (ROOT / "docs/api/README.md").read_text(encoding="utf-8")
    assert f"`src.main.process_publications({ast.unparse(pipeline.args)})`" in guide
    assert '`NLP_SETTINGS["spacy_model"]`' in guide


def test_setup_guide_matches_packaging_and_vault_exclusion() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    guide = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "`pyproject.toml`" in guide
    assert project["requires-python"] in guide
    assert project["scripts"]["publication-parser"] in guide
    assert "requirements.txt" not in guide and "setup.py" not in guide
    assert "/obsidian/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "`obsidian/`" in guide and "ignored by Git" in guide
    for rel in ("docs/usage.md", "docs/manuscript/03_limits.md"):
        assert "retained vault" not in (ROOT / rel).read_text(encoding="utf-8").lower(), rel


def test_goettems_local_images_exist() -> None:
    paper = ROOT / "texts/goettems_physics_2024.md"
    text = paper.read_text(encoding="utf-8")
    for target in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
        if "://" not in target:
            assert (paper.parent / target).is_file(), target
