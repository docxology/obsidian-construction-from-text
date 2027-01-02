"""Tests for the markdown parser."""

import os
import tempfile
import unittest
from pathlib import Path

from src.parsers.markdown_parser import MarkdownParser
from src.config import PARSER_SETTINGS

class TestMarkdownParser(unittest.TestCase):
    """Test cases for the MarkdownParser class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = MarkdownParser(PARSER_SETTINGS)
        
        # Create a temporary test file
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_file_path = os.path.join(self.temp_dir.name, "test_author_paper_2023.md")
        
        # Sample markdown content
        self.test_content = """# Test Paper Title

__Paper Type:__ Research

## M1: System Overview
*   **Vector ID:** M1
*   **Vector Type:** Overview

### **1.1 System Description**

*   **Vector ID:** M1.1
*   **Vector Type:** Description
    *   Content: This is a test description of a system.
    *   CT-GIN Mapping: Test mapping
    *   Implicit/Explicit: Explicit

## M2: Energy Flow
*   **Vector ID:** M2
*   **Vector Type:** Energy

### **2.1 Energy Input**

*   **Vector ID:** M2.1
*   **Vector Type:** Input
    *   Content: This is a test description of energy input.
"""
        
        # Write the test content to the file
        with open(self.test_file_path, 'w', encoding='utf-8') as f:
            f.write(self.test_content)
    
    def tearDown(self):
        """Tear down test fixtures."""
        self.temp_dir.cleanup()
    
    def test_parse_file(self):
        """Test parsing a single markdown file."""
        result = self.parser.parse_file(self.test_file_path)
        
        # Check metadata
        self.assertEqual(result['metadata']['author'], 'test_author')
        self.assertEqual(result['metadata']['title'], 'paper')
        self.assertEqual(result['metadata']['year'], '2023')
        self.assertEqual(result['metadata']['title_text'], 'Test Paper Title')
        self.assertEqual(result['metadata']['paper_type'], 'Research')
        
        # Check sections
        self.assertEqual(
            [(section['title'], section['level']) for section in result['sections']],
            [
                ('M1: System Overview', 2),
                ('1.1 System Description', 3),
                ('M2: Energy Flow', 2),
                ('2.1 Energy Input', 3),
            ],
        )
        
        # Check vectors
        self.assertEqual(
            [(vector['vector_id'], vector['vector_type']) for vector in result['vectors']],
            [
                ('M1', 'Overview'),
                ('M1.1', 'Description'),
                ('M2', 'Energy'),
                ('M2.1', 'Input'),
            ],
        )
        self.assertEqual(
            result['vectors'][3]['content'],
            'This is a test description of energy input.',
        )

    def test_plain_and_bold_headings_have_same_section_bodies_and_vectors(self):
        sections = [
            (2, 'Garden Overview', 'M1', 'Overview', 'The Community Garden shares tools.'),
            (3, 'Plant Inventory', 'M1.1', 'Inventory', 'Seed Library records the packets.'),
            (4, 'Seed Details', 'M1.1.1', 'Detail', 'Packets are filed by variety.'),
        ]
        source = Path(self.test_file_path)
        plain = '# Garden Fixture\n\n'
        bold = plain
        expected_sections = []
        expected_vectors = []
        for level, title, vector_id, vector_type, description in sections:
            marker = '#' * level
            body = (
                f'**Vector ID:** {vector_id}\n**Vector Type:** {vector_type}\n\n'
                f'Content: {description}'
            )
            plain += f'{marker} {title}\n\n{body}\n\n'
            bold += f'{marker} **{title}**\n\n{body}\n\n'
            expected_sections.append({'level': level, 'title': title, 'content': body})
            expected_vectors.append({
                'vector_id': vector_id,
                'vector_type': vector_type,
                'content': description,
                'section_title': title,
                'section_level': level,
                'section_content': body,
            })

        for markdown in (plain, bold):
            with self.subTest(markdown=markdown):
                source.write_text(markdown, encoding='utf-8')
                result = self.parser.parse_file(self.test_file_path)
                self.assertEqual(result['sections'], expected_sections)
                self.assertEqual(result['vectors'], expected_vectors)

    def test_fenced_heading_lines_stay_in_the_enclosing_section(self):
        source = Path(self.test_file_path)
        for marker in ("`", "~"):
            with self.subTest(marker=marker):
                short = marker * 3
                fence = marker * 4
                body = (
                    "An example follows.\n\n"
                    f"   {fence}text\n"
                    f"{short}\n"
                    "## Not a heading\n"
                    f"{fence} still part of the example\n"
                    "### Also code\n"
                    f"   {fence}\n\n"
                    "Still in the introduction."
                )
                source.write_text(
                    f"## Introduction\n\n{body}\n\n## Findings\n\nEvidence.",
                    encoding="utf-8",
                )

                self.assertEqual(
                    self.parser.parse_file(self.test_file_path)["sections"],
                    [
                        {"level": 2, "title": "Introduction", "content": body},
                        {"level": 2, "title": "Findings", "content": "Evidence."},
                    ],
                )

    def test_configured_heading_level_ignores_inline_markers(self):
        parser = MarkdownParser({**PARSER_SETTINGS, 'section_markers': ['####']})
        source = Path(self.test_file_path)
        body = 'The Markdown token #### stays part of this sentence.'
        source.write_text(f'## Ignored\n\n#### Details\n\n{body}', encoding='utf-8')

        self.assertEqual(
            parser.parse_file(self.test_file_path)['sections'],
            [{'level': 4, 'title': 'Details', 'content': body}],
        )
    
    def test_parse_directory(self):
        """Test parsing a directory of markdown files."""
        # Create a second test file
        test_file2_path = os.path.join(self.temp_dir.name, "another_author_paper_2022.md")
        with open(test_file2_path, 'w', encoding='utf-8') as f:
            f.write(self.test_content)
        
        # Parse the directory
        results = self.parser.parse_directory(self.temp_dir.name)
        
        # Check that both files were parsed
        self.assertEqual(len(results), 2)
        
        # Check that the metadata was extracted correctly
        authors = [r['metadata']['author'] for r in results]
        self.assertIn('test_author', authors)
        self.assertIn('another_author', authors)
        
        years = [r['metadata']['year'] for r in results]
        self.assertIn('2023', years)
        self.assertIn('2022', years)

    def test_parse_directory_is_sorted_and_reproducible(self):
        """Files are parsed in sorted order and output is independent of filesystem order."""
        from src.obsidian.obsidian_generator import ObsidianGenerator
        from src.config import OBSIDIAN_SETTINGS

        names = ["c_z_2020.md", "b_y_2021.md", "a_x_2022.md"]
        outputs = []
        for order in (names, list(reversed(names))):
            with tempfile.TemporaryDirectory() as input_dir, tempfile.TemporaryDirectory() as vault_dir:
                for name in order:
                    Path(input_dir, name).write_text(
                        f"# {name}\n\n## Section\n\nText for {name}.\n",
                        encoding="utf-8",
                    )
                results = self.parser.parse_directory(input_dir)
                self.assertEqual(
                    [r["metadata"]["basename"] for r in results],
                    ["a_x_2022", "b_y_2021", "c_z_2020"],
                )
                generator = ObsidianGenerator({**OBSIDIAN_SETTINGS, "obsidian_dir": vault_dir})
                self.assertTrue(generator.generate_knowledge_base({
                    "parsed_publications": results,
                    "entity_extraction": {"all_entities": {}, "publication_entities": []},
                    "topic_extraction": {"topics": [], "document_topics": []},
                }))
                outputs.append((
                    Path(vault_dir, "graph_data.json").read_bytes(),
                    Path(vault_dir, "index.md").read_bytes(),
                ))
        self.assertEqual(outputs[0], outputs[1])

if __name__ == '__main__':
    unittest.main()
