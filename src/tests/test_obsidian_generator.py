"""Tests for the Obsidian vault generator."""

import json
import os
import tempfile
import unittest
from pathlib import Path

from src.config import OBSIDIAN_SETTINGS
from src.obsidian.obsidian_generator import ObsidianGenerator
from src.utils.text_utils import generate_slug


class TestObsidianGenerator(unittest.TestCase):
    """Test cases for the ObsidianGenerator class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.obsidian_dir = os.path.join(self.temp_dir.name, "obsidian")
        self.generator = ObsidianGenerator({
            **OBSIDIAN_SETTINGS,
            "obsidian_dir": self.obsidian_dir,
        })

    def tearDown(self):
        """Tear down test fixtures."""
        self.temp_dir.cleanup()

    def _entity_results(self, occurrences_by_entity):
        all_entities = {}
        for entity, (section_count, vector_count) in occurrences_by_entity.items():
            all_entities[entity] = {
                "total_occurrences": section_count + vector_count,
                "publications": [{
                    "metadata": {
                        "basename": f"author_{entity.lower().replace(' ', '_')}_2024",
                        "title_text": f"{entity} Paper",
                    },
                    "occurrences": {
                        "sections": [{"title": f"Section {index}"} for index in range(section_count)],
                        "vectors": [{"id": f"M{index}", "type": "Overview"} for index in range(vector_count)],
                    },
                }],
            }
        return {
            "parsed_publications": [],
            "entity_extraction": {
                "all_entities": all_entities,
                "publication_entities": [],
            },
            "topic_extraction": {"topics": [], "document_topics": []},
        }

    def test_occurrence_summary_counts_hidden_entries(self):
        """The omitted-occurrence count is computed for each list independently."""
        cases = {
            "Four Sections": (4, 0, 1),
            "Five Vectors": (2, 5, 2),
            "Five Sections": (5, 2, 2),
            "Both Over": (5, 5, 4),
            "Exact Cap": (3, 3, None),
        }
        results = self._entity_results({
            entity: (sections, vectors)
            for entity, (sections, vectors, _) in cases.items()
        })

        self.assertTrue(self.generator.generate_knowledge_base(results))

        for entity, (_, _, expected) in cases.items():
            note_path = os.path.join(
                self.obsidian_dir, "Entities", f"{generate_slug(entity)}.md"
            )
            content = Path(note_path).read_text(encoding="utf-8")
            self.assertNotIn("and 0 more occurrences", content)
            if expected is None:
                self.assertNotIn("more occurrences", content)
            else:
                self.assertIn(f"...and {expected} more occurrences", content)

    def test_generates_entity_links_and_graph_data(self):
        """Generated notes link publications and entities with graph edges."""
        extraction = {
            "parsed_publications": [{
                "metadata": {
                    "basename": "author_paper_2024",
                    "title_text": "Paper Title",
                    "author": "Author",
                    "year": "2024",
                },
                "sections": [],
                "vectors": [],
            }],
            "entity_extraction": {
                "all_entities": {
                    "Machine Learning": {
                        "total_occurrences": 1,
                        "publications": [{
                            "metadata": {
                                "basename": "author_paper_2024",
                                "title_text": "Paper Title",
                            },
                            "occurrences": {
                                "sections": [{"title": "Introduction"}],
                                "vectors": [],
                            },
                        }],
                    },
                },
                "publication_entities": [{
                    "metadata": {"basename": "author_paper_2024"},
                    "entities": {"Machine Learning": {"sections": [{"title": "Introduction"}]}},
                }],
            },
            "topic_extraction": {"topics": [], "document_topics": []},
        }

        self.assertTrue(self.generator.generate_knowledge_base(extraction))

        publication_note = Path(
            self.obsidian_dir,
            "Publications",
            f"{generate_slug('author_paper_2024')}.md",
        ).read_text(encoding="utf-8")
        self.assertIn("[[../Entities/machine-learning|Machine Learning]]", publication_note)

        graph = json.loads(
            Path(self.obsidian_dir, "graph_data.json").read_text(encoding="utf-8")
        )
        node_ids = {node["id"] for node in graph["nodes"]}
        publication_node = f"publication:{generate_slug('author_paper_2024')}"
        self.assertIn("entity:machine-learning", node_ids)
        self.assertIn(publication_node, node_ids)

        edges = {
            (edge["source"], edge["target"], edge["type"])
            for edge in graph["edges"]
        }
        self.assertIn(
            ("entity:machine-learning", publication_node, "referenced_in"),
            edges,
        )
        self.assertIn(
            (publication_node, "entity:machine-learning", "contains"),
            edges,
        )


if __name__ == "__main__":
    unittest.main()
