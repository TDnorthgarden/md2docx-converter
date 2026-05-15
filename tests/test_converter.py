"""Tests for md2docx converter."""

import tempfile
from pathlib import Path

import pytest

from md2docx import convert_file, convert_string
from md2docx.config import Config
from md2docx.parser import MarkdownParser


FIXTURES_DIR = Path(__file__).parent / "fixtures"


class TestMarkdownParser:
    """Test Markdown parser."""

    def setup_method(self):
        self.parser = MarkdownParser()

    def test_parse_headings(self):
        text = "# H1\n## H2\n### H3"
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 3
        assert elements[0].type == "heading"
        assert elements[0].level == 1
        assert elements[1].level == 2
        assert elements[2].level == 3

    def test_parse_paragraph(self):
        text = "This is a paragraph."
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 1
        assert elements[0].type == "paragraph"
        assert elements[0].content == "This is a paragraph."

    def test_parse_unordered_list(self):
        text = "- Item 1\n- Item 2\n- Item 3"
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 1
        assert elements[0].type == "unordered_list"
        assert len(elements[0].children) == 3

    def test_parse_ordered_list(self):
        text = "1. First\n2. Second\n3. Third"
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 1
        assert elements[0].type == "ordered_list"
        assert len(elements[0].children) == 3

    def test_parse_code_block(self):
        text = "```python\nprint('hello')\n```"
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 1
        assert elements[0].type == "code_block"
        assert "print('hello')" in elements[0].content

    def test_parse_table(self):
        text = "| A | B |\n|---|---|\n| 1 | 2 |"
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 1
        assert elements[0].type == "table"

    def test_parse_blockquote(self):
        text = "> This is a quote\n> with multiple lines"
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 1
        assert elements[0].type == "blockquote"

    def test_parse_horizontal_rule(self):
        text = "---"
        elements = self.parser.parse_to_elements(text)

        assert len(elements) == 1
        assert elements[0].type == "hr"


class TestConverter:
    """Test document converter."""

    def test_convert_simple_string(self):
        text = "# Hello\n\nWorld"
        doc = convert_string(text)

        assert doc is not None
        assert len(doc.paragraphs) > 0

    def test_convert_with_styles(self):
        text = "**Bold** and *italic*"
        doc = convert_string(text)

        assert doc is not None

    def test_convert_to_file(self):
        text = "# Test\n\nContent"
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            output_path = Path(f.name)

        try:
            convert_string(text, output_path)
            assert output_path.exists()
            assert output_path.stat().st_size > 0
        finally:
            output_path.unlink()

    def test_convert_sample_file(self):
        sample_file = FIXTURES_DIR / "sample.md"
        if not sample_file.exists():
            pytest.skip("Sample file not found")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            output_path = Path(f.name)

        try:
            result = convert_file(sample_file, output_path)
            assert result == output_path
            assert output_path.exists()
        finally:
            output_path.unlink()

    def test_convert_simple_file(self):
        simple_file = FIXTURES_DIR / "simple.md"
        if not simple_file.exists():
            pytest.skip("Simple file not found")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            output_path = Path(f.name)

        try:
            result = convert_file(simple_file, output_path)
            assert result == output_path
            assert output_path.exists()
        finally:
            output_path.unlink()

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            convert_file("nonexistent.md")

    def test_custom_config(self):
        config = Config()
        config.fonts.chinese = "微软雅黑"
        config.styles.font_size = 14

        text = "# Test"
        doc = convert_string(text, config=config)

        assert doc is not None


class TestConfig:
    """Test configuration."""

    def test_default_config(self):
        config = Config()
        assert config.fonts.chinese == "宋体"
        assert config.fonts.english == "Arial"
        assert config.styles.font_size == 12

    def test_config_from_file(self):
        import yaml

        config_data = {
            "fonts": {"chinese": "微软雅黑", "code": "Courier New"},
            "styles": {"font_size": 14},
        }

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False
        ) as f:
            yaml.dump(config_data, f)
            config_path = Path(f.name)

        try:
            config = Config.from_file(config_path)
            assert config.fonts.chinese == "微软雅黑"
            assert config.fonts.code == "Courier New"
            assert config.styles.font_size == 14
        finally:
            config_path.unlink()
