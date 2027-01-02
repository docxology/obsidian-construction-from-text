"""Tests for the optional CLI NLP model path and filename convention."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.config import NLP_SETTINGS
from src.main import process_publications
from src.utils.file_utils import get_file_metadata


class TestOptionalNlpModel(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.texts = Path(self.temp.name) / "texts"
        self.vault = Path(self.temp.name) / "vault"
        self.texts.mkdir()
        (self.texts / "test_author_paper_2024.md").write_text(
            "# Test Paper Title\n\n## Method\n\nJohn Smith works at Stanford University.\n",
            encoding="utf-8",
        )

    def test_offline_default_does_not_load_spacy(self) -> None:
        with patch("src.extractors.entity_extractor.spacy.load") as load:
            with patch("src.extractors.entity_extractor.nltk.data.find", side_effect=LookupError):
                with patch("src.extractors.entity_extractor.nltk.download"):
                    self.assertTrue(
                        process_publications(str(self.texts), str(self.vault), skip_topics=True)
                    )
        load.assert_not_called()

    def test_use_nlp_model_logs_fallback_when_model_unavailable(self) -> None:
        with patch("src.extractors.entity_extractor.spacy.load", side_effect=OSError("missing model")):
            with patch("src.extractors.entity_extractor.nltk.data.find", side_effect=LookupError):
                with patch("src.extractors.entity_extractor.nltk.download"):
                    with self.assertLogs("src.main", level="WARNING") as logs:
                        self.assertTrue(
                            process_publications(
                                str(self.texts),
                                str(self.vault),
                                skip_topics=True,
                                use_nlp_model=True,
                            )
                        )
        self.assertIn("falling back to rule-based entity extraction", "\n".join(logs.output))
        self.assertIn(NLP_SETTINGS["spacy_model"], "\n".join(logs.output))

    def test_use_nlp_model_accepts_a_loaded_model(self) -> None:
        class FakeDoc:
            def __init__(self, _text: str) -> None:
                self.ents: list[object] = []

        class FakeNlp:
            def __call__(self, text: str) -> FakeDoc:
                return FakeDoc(text)

        with patch("src.extractors.entity_extractor.spacy.load", return_value=FakeNlp()) as load:
            with patch("src.extractors.entity_extractor.nltk.data.find", side_effect=LookupError):
                with patch("src.extractors.entity_extractor.nltk.download"):
                    self.assertTrue(
                        process_publications(
                            str(self.texts),
                            str(self.vault),
                            skip_topics=True,
                            use_nlp_model=True,
                        )
                    )
        load.assert_called_once_with(NLP_SETTINGS["spacy_model"])


class TestMultiwordTitleFilenameConvention(unittest.TestCase):
    def test_hyphenated_multiword_title_segment_is_preserved(self) -> None:
        metadata = get_file_metadata("de_nicola_graphene-based-materials_2020.md")
        self.assertEqual(metadata["author"], "de_nicola")
        self.assertEqual(metadata["title"], "graphene-based-materials")
        self.assertEqual(metadata["year"], "2020")
        metadata_path = os.path.join("tmp", "single_title_2024.md")
        self.assertEqual(get_file_metadata(metadata_path)["title"], "title")


class TestVaultWriteFailure(unittest.TestCase):
    def test_cli_fails_when_publication_note_cannot_be_written(self) -> None:
        root = Path(__file__).resolve().parents[2]
        fixture = root / "docs/examples/garden/garden_inventory_2026.md"
        with tempfile.TemporaryDirectory() as directory:
            texts = Path(directory) / "texts"
            texts.mkdir()
            (texts / fixture.name).write_bytes(fixture.read_bytes())
            vault = Path(directory) / "vault"
            blocked_note = vault / "Publications" / "gardeninventory2026.md"
            blocked_note.mkdir(parents=True)

            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.cli",
                    "--texts_dir",
                    str(texts),
                    "--obsidian_dir",
                    str(vault),
                    "--skip_topics",
                ],
                cwd=root,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(f"Failed to save file {blocked_note}", result.stdout)
            self.assertFalse((vault / "index.md").exists())
            self.assertFalse((vault / "graph_data.json").exists())


if __name__ == "__main__":
    unittest.main()
