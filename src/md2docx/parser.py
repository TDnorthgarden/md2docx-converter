"""Markdown parser using markdown library."""

from dataclasses import dataclass, field
from typing import Optional
import re

import markdown
from markdown.extensions.tables import TableExtension
from markdown.extensions.fenced_code import FencedCodeExtension
from markdown.extensions.codehilite import CodeHiliteExtension
from markdown.extensions.toc import TocExtension


@dataclass
class MarkdownElement:
    """Base class for parsed Markdown elements."""
    type: str
    content: str = ""
    level: int = 0
    children: list = field(default_factory=list)
    attrs: dict = field(default_factory=dict)


@dataclass
class TableData:
    """Table structure."""
    headers: list[list[MarkdownElement]] = field(default_factory=list)
    rows: list[list[list[MarkdownElement]]] = field(default_factory=list)
    alignments: list[str] = field(default_factory=list)


class MarkdownParser:
    """Parse Markdown text into structured elements."""

    def __init__(self):
        self.md = markdown.Markdown(
            extensions=[
                TableExtension(),
                FencedCodeExtension(),
                CodeHiliteExtension(),
                TocExtension(permalink=False),
                "markdown.extensions.meta",
                "markdown.extensions.footnotes",
                "markdown.extensions.def_list",
                "markdown.extensions.attr_list",
            ]
        )

    def parse(self, text: str) -> tuple[Optional[dict], str]:
        """
        Parse Markdown text and return (metadata, html).

        Args:
            text: Markdown text to parse

        Returns:
            Tuple of (metadata dict, HTML string)
        """
        # Reset parser state
        self.md.reset()

        # Parse the text
        html = self.md.convert(text)

        # Extract metadata if present
        meta = getattr(self.md, "Meta", None)

        return meta, html

    def parse_to_elements(self, text: str) -> list[MarkdownElement]:
        """
        Parse Markdown text into a list of elements.

        This is a simplified parser that extracts basic structure.
        For complex cases, we rely on the markdown library's HTML output.
        """
        elements = []
        lines = text.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i]

            # Empty line
            if not line.strip():
                i += 1
                continue

            # Heading
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading_match:
                level = len(heading_match.group(1))
                content = heading_match.group(2).strip()
                elements.append(MarkdownElement(
                    type="heading",
                    content=content,
                    level=level
                ))
                i += 1
                continue

            # Fenced code block
            if line.strip().startswith("```"):
                lang = line.strip()[3:].strip()
                code_lines = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    code_lines.append(lines[i])
                    i += 1
                i += 1  # Skip closing ```
                elements.append(MarkdownElement(
                    type="code_block",
                    content="\n".join(code_lines),
                    attrs={"language": lang}
                ))
                continue

            # Table
            if "|" in line and i + 1 < len(lines) and re.match(r"^[\s|:-]+$", lines[i + 1]):
                table_data = self._parse_table(lines, i)
                if table_data:
                    elements.append(MarkdownElement(
                        type="table",
                        attrs={"table_data": table_data}
                    ))
                    i += len(table_data.headers) + len(table_data.rows) + 1
                    continue

            # Unordered list
            if re.match(r"^[\s]*[-*+]\s", line):
                list_items = []
                while i < len(lines) and re.match(r"^[\s]*[-*+]\s", lines[i]):
                    item_match = re.match(r"^([\s]*)[-*+]\s+(.+)$", lines[i])
                    if item_match:
                        indent = len(item_match.group(1))
                        content = item_match.group(2)
                        list_items.append((indent, content))
                    i += 1
                elements.append(MarkdownElement(
                    type="unordered_list",
                    children=[
                        MarkdownElement(type="list_item", content=item[1])
                        for item in list_items
                    ]
                ))
                continue

            # Ordered list
            if re.match(r"^[\s]*\d+\.\s", line):
                list_items = []
                while i < len(lines) and re.match(r"^[\s]*\d+\.\s", lines[i]):
                    item_match = re.match(r"^([\s]*)\d+\.\s+(.+)$", lines[i])
                    if item_match:
                        indent = len(item_match.group(1))
                        content = item_match.group(2)
                        list_items.append((indent, content))
                    i += 1
                elements.append(MarkdownElement(
                    type="ordered_list",
                    children=[
                        MarkdownElement(type="list_item", content=item[1])
                        for item in list_items
                    ]
                ))
                continue

            # Blockquote
            if line.strip().startswith(">"):
                quote_lines = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    quote_content = re.sub(r"^>\s?", "", lines[i])
                    quote_lines.append(quote_content)
                    i += 1
                elements.append(MarkdownElement(
                    type="blockquote",
                    content="\n".join(quote_lines)
                ))
                continue

            # Horizontal rule
            if re.match(r"^[-*_]{3,}\s*$", line.strip()):
                elements.append(MarkdownElement(type="hr"))
                i += 1
                continue

            # Default: paragraph
            para_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not self._is_special_line(lines[i]):
                para_lines.append(lines[i])
                i += 1
            elements.append(MarkdownElement(
                type="paragraph",
                content=" ".join(para_lines)
            ))

        return elements

    def _parse_table(self, lines: list[str], start: int) -> Optional[TableData]:
        """Parse a Markdown table starting at the given line."""
        if start + 1 >= len(lines):
            return None

        # Parse header
        header_line = lines[start]
        headers = [cell.strip() for cell in header_line.split("|") if cell.strip()]

        # Parse alignment row
        align_line = lines[start + 1]
        alignments = []
        for cell in align_line.split("|"):
            cell = cell.strip()
            if cell.startswith(":") and cell.endswith(":"):
                alignments.append("center")
            elif cell.endswith(":"):
                alignments.append("right")
            elif cell.startswith(":"):
                alignments.append("left")
            else:
                alignments.append("left")

        # Parse data rows
        rows = []
        i = start + 2
        while i < len(lines) and "|" in lines[i]:
            row = [cell.strip() for cell in lines[i].split("|") if cell.strip()]
            if row:
                rows.append(row)
            i += 1

        return TableData(
            headers=[[MarkdownElement(type="text", content=h)] for h in headers],
            rows=[[[MarkdownElement(type="text", content=cell)] for cell in row] for row in rows],
            alignments=alignments[:len(headers)]
        )

    def _is_special_line(self, line: str) -> bool:
        """Check if a line starts a special block."""
        stripped = line.strip()
        return (
            stripped.startswith("#")
            or stripped.startswith("```")
            or stripped.startswith(">")
            or stripped.startswith("- ")
            or stripped.startswith("* ")
            or re.match(r"^\d+\.\s", stripped)
            or re.match(r"^[-*_]{3,}\s*$", stripped)
            or ("|" in stripped)
        )
