"""Tests for the topic extractor."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.config import EXTRACTION_SETTINGS
from src.extractors.topic_extractor import TopicExtractor


class TestTopicExtractor(unittest.TestCase):
    """Test cases for the TopicExtractor class."""

    @staticmethod
    def _publication(author, year, text):
        return {
            "metadata": {
                "author": author,
                "title": "paper",
                "year": year,
                "basename": f"{author.lower()}_paper_{year}",
            },
            "sections": [{"title": "Content", "content": text}],
            "vectors": [],
        }

    def test_nltk_resources_use_installed_locations_without_downloads(self):
        """Installed resources are found under their real NLTK paths."""
        with patch("src.extractors.topic_extractor.nltk.data.find") as find, \
             patch("src.extractors.topic_extractor.nltk.download") as download, \
             patch("src.extractors.topic_extractor.stopwords",
                   SimpleNamespace(words=lambda language: ["the", "and"])), \
             patch("src.extractors.topic_extractor.WordNetLemmatizer"):
            extractor = TopicExtractor(EXTRACTION_SETTINGS)

        self.assertTrue(extractor.nltk_initialized)
        self.assertEqual(
            [call.args[0] for call in find.call_args_list],
            ["tokenizers/punkt_tab", "corpora/stopwords", "corpora/wordnet"],
        )
        download.assert_not_called()

    def test_missing_resource_downloads_the_matching_package(self):
        """A missing resource is downloaded using its NLTK package name."""
        def fake_find(path):
            if path == "corpora/wordnet":
                raise LookupError(path)
            return path

        with patch("src.extractors.topic_extractor.nltk.data.find", side_effect=fake_find), \
             patch("src.extractors.topic_extractor.nltk.download") as download, \
             patch("src.extractors.topic_extractor.stopwords",
                   SimpleNamespace(words=lambda language: ["the"])), \
             patch("src.extractors.topic_extractor.WordNetLemmatizer"):
            TopicExtractor(EXTRACTION_SETTINGS)

        download.assert_called_once_with("wordnet", quiet=True)

    def test_single_document_is_skipped_with_warning(self):
        """A one-document corpus logs an explicit skip message."""
        with patch.object(TopicExtractor, "_ensure_nltk_resources"):
            extractor = TopicExtractor(EXTRACTION_SETTINGS)

        publications = [self._publication("Author", "2024", "solar energy photovoltaic panels")]
        with self.assertLogs("src.extractors.topic_extractor", level="WARNING") as logs:
            result = extractor.extract_topics(publications)

        self.assertEqual(result, {"topics": [], "document_topics": []})
        self.assertIn("need at least 2 documents", "\n".join(logs.output))

    def test_two_documents_extract_valid_topics(self):
        """Two documents produce topics with a valid component count."""
        with patch.object(TopicExtractor, "_ensure_nltk_resources"):
            extractor = TopicExtractor(EXTRACTION_SETTINGS)

        publications = [
            self._publication(
                "Author", "2024",
                "solar energy photovoltaic panels sunlight electricity",
            ),
            self._publication(
                "Other", "2025",
                "community garden seed library vegetables soil compost",
            ),
        ]
        result = extractor.extract_topics(publications)

        self.assertGreaterEqual(len(result["topics"]), 1)
        self.assertLessEqual(len(result["topics"]), 2)
        self.assertEqual(len(result["document_topics"]), 2)
        for topic in result["topics"]:
            self.assertTrue(topic["top_terms"])

    def test_empty_input_returns_empty_result(self):
        """An empty publication list yields no topics."""
        with patch.object(TopicExtractor, "_ensure_nltk_resources"):
            extractor = TopicExtractor(EXTRACTION_SETTINGS)

        self.assertEqual(
            extractor.extract_topics([]),
            {"topics": [], "document_topics": []},
        )


if __name__ == "__main__":
    unittest.main()
