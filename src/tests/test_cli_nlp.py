"""Tests for the optional CLI NLP model path and filename convention."""

from __future__ import annotations

import os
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


if __name__ == "__main__":
    unittest.main()
