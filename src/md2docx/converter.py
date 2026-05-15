"""Convert Markdown to Word documents."""

from pathlib import Path
from typing import Optional, Union
import re

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

from .config import Config
from .parser import MarkdownParser, MarkdownElement, TableData


class DocxConverter:
    """Convert parsed Markdown elements to Word document."""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.doc = Document()
        self._setup_styles()

    def _setup_styles(self):
        """Set up document styles."""
        styles = self.doc.styles

        # Configure normal style
        normal = styles["Normal"]
        normal.font.size = Pt(self.config.styles.font_size)
        normal.font.name = self.config.fonts.english
        normal.paragraph_format.line_spacing = self.config.styles.line_spacing
        normal.paragraph_format.space_after = Pt(self.config.styles.paragraph_spacing)

        # Set East Asian font
        rpr = normal.element.rPr
        if rpr is None:
            rpr = normal.element.makeelement(qn("w:rPr"), {})
            normal.element.append(rpr)
        rFonts = rpr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = rpr.makeelement(qn("w:rFonts"), {})
            rpr.append(rFonts)
        rFonts.set(qn("w:eastAsia"), self.config.fonts.chinese)

        # Configure heading styles
        for i in range(1, 7):
            style_name = f"Heading {i}"
            if style_name in styles:
                heading = styles[style_name]
                heading.font.size = Pt(max(24 - (i - 1) * 2, 12))
                heading.font.bold = True
                heading.font.name = self.config.fonts.english

                # Set East Asian font for headings
                rpr = heading.element.rPr
                if rpr is None:
                    rpr = heading.element.makeelement(qn("w:rPr"), {})
                    heading.element.append(rpr)
                rFonts = rpr.find(qn("w:rFonts"))
                if rFonts is None:
                    rFonts = rpr.makeelement(qn("w:rFonts"), {})
                    rpr.append(rFonts)
                rFonts.set(qn("w:eastAsia"), self.config.fonts.chinese)

    def convert_elements(self, elements: list[MarkdownElement]):
        """Convert parsed elements to Word document."""
        for element in elements:
            self._convert_element(element)

    def _convert_element(self, element: MarkdownElement):
        """Convert a single element."""
        converters = {
            "heading": self._convert_heading,
            "paragraph": self._convert_paragraph,
            "code_block": self._convert_code_block,
            "unordered_list": self._convert_unordered_list,
            "ordered_list": self._convert_ordered_list,
            "blockquote": self._convert_blockquote,
            "table": self._convert_table,
            "hr": self._convert_hr,
        }

        converter = converters.get(element.type)
        if converter:
            converter(element)

    def _convert_heading(self, element: MarkdownElement):
        """Convert heading element."""
        level = min(element.level, 6)
        heading = self.doc.add_heading(level=level)

        # Parse inline formatting
        self._add_formatted_text(heading, element.content)

    def _convert_paragraph(self, element: MarkdownElement):
        """Convert paragraph element."""
        para = self.doc.add_paragraph()
        self._add_formatted_text(para, element.content)

    def _convert_code_block(self, element: MarkdownElement):
        """Convert code block element."""
        # Add code block with monospace font
        para = self.doc.add_paragraph()
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(6)

        run = para.add_run(element.content)
        run.font.name = self.config.fonts.code
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

        # Add light gray background
        shading = run.element.makeelement(qn("w:shd"), {
            qn("w:fill"): "F5F5F5",
            qn("w:val"): "clear",
        })
        run.element.rPr.append(shading)

    def _convert_unordered_list(self, element: MarkdownElement):
        """Convert unordered list element."""
        for child in element.children:
            para = self.doc.add_paragraph(style="List Bullet")
            self._add_formatted_text(para, child.content)

    def _convert_ordered_list(self, element: MarkdownElement):
        """Convert ordered list element."""
        for child in element.children:
            para = self.doc.add_paragraph(style="List Number")
            self._add_formatted_text(para, child.content)

    def _convert_blockquote(self, element: MarkdownElement):
        """Convert blockquote element."""
        para = self.doc.add_paragraph()
        para.paragraph_format.left_indent = Cm(1)
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(6)

        # Add left border via XML
        pPr = para._element.get_or_add_pPr()
        pBdr = pPr.makeelement(qn("w:pBdr"), {})
        left = pBdr.makeelement(qn("w:left"), {
            qn("w:val"): "single",
            qn("w:sz"): "12",
            qn("w:space"): "4",
            qn("w:color"): "CCCCCC",
        })
        pBdr.append(left)
        pPr.append(pBdr)

        self._add_formatted_text(para, element.content)

    def _convert_table(self, element: MarkdownElement):
        """Convert table element."""
        table_data: TableData = element.attrs.get("table_data")
        if not table_data:
            return

        num_cols = len(table_data.headers)
        if num_cols == 0:
            return

        # Create table
        table = self.doc.add_table(
            rows=1 + len(table_data.rows),
            cols=num_cols,
            style="Table Grid"
        )

        # Fill header row
        for i, header in enumerate(table_data.headers):
            cell = table.rows[0].cells[i]
            cell.text = ""
            para = cell.paragraphs[0]
            for elem in header:
                run = para.add_run(elem.content)
                run.bold = True

            # Apply alignment
            align = table_data.alignments[i] if i < len(table_data.alignments) else "left"
            if align == "center":
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif align == "right":
                para.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        # Fill data rows
        for row_idx, row in enumerate(table_data.rows):
            for col_idx, cell_content in enumerate(row):
                if col_idx < num_cols:
                    cell = table.rows[row_idx + 1].cells[col_idx]
                    cell.text = ""
                    para = cell.paragraphs[0]
                    for elem in cell_content:
                        para.add_run(elem.content)

                    # Apply alignment
                    align = table_data.alignments[col_idx] if col_idx < len(table_data.alignments) else "left"
                    if align == "center":
                        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    elif align == "right":
                        para.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    def _convert_hr(self, element: MarkdownElement):
        """Convert horizontal rule element."""
        para = self.doc.add_paragraph()
        para.paragraph_format.space_before = Pt(12)
        para.paragraph_format.space_after = Pt(12)

        # Add bottom border to simulate HR
        pPr = para._element.get_or_add_pPr()
        pBdr = pPr.makeelement(qn("w:pBdr"), {})
        bottom = pBdr.makeelement(qn("w:bottom"), {
            qn("w:val"): "single",
            qn("w:sz"): "6",
            qn("w:space"): "1",
            qn("w:color"): "CCCCCC",
        })
        pBdr.append(bottom)
        pPr.append(pBdr)

    def _add_formatted_text(self, paragraph, text: str):
        """Add text with inline formatting to a paragraph."""
        # Pattern for inline formatting
        patterns = [
            (r"\*\*\*(.+?)\*\*\*", "bold_italic"),
            (r"\*\*(.+?)\*\*", "bold"),
            (r"\*(.+?)\*", "italic"),
            (r"~~(.+?)~~", "strikethrough"),
            (r"`(.+?)`", "code"),
            (r"\[([^\]]+)\]\(([^)]+)\)", "link"),
            (r"!\[([^\]]*)\]\(([^)]+)\)", "image"),
        ]

        # Simple approach: split by patterns and add runs
        remaining = text
        while remaining:
            # Find the earliest match
            earliest_match = None
            earliest_pos = len(remaining)
            earliest_type = None

            for pattern, fmt_type in patterns:
                match = re.search(pattern, remaining)
                if match and match.start() < earliest_pos:
                    earliest_match = match
                    earliest_pos = match.start()
                    earliest_type = fmt_type

            if earliest_match is None:
                # No more formatting, add remaining text
                if remaining:
                    paragraph.add_run(remaining)
                break

            # Add text before the match
            if earliest_pos > 0:
                paragraph.add_run(remaining[:earliest_pos])

            # Add formatted text
            if earliest_type == "bold_italic":
                run = paragraph.add_run(earliest_match.group(1))
                run.bold = True
                run.italic = True
            elif earliest_type == "bold":
                run = paragraph.add_run(earliest_match.group(1))
                run.bold = True
            elif earliest_type == "italic":
                run = paragraph.add_run(earliest_match.group(1))
                run.italic = True
            elif earliest_type == "strikethrough":
                run = paragraph.add_run(earliest_match.group(1))
                run.font.strike = True
            elif earliest_type == "code":
                run = paragraph.add_run(earliest_match.group(1))
                run.font.name = self.config.fonts.code
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor(0xC7, 0x25, 0x4E)
            elif earliest_type == "link":
                # For MVP, just add the text (link functionality needs more work)
                run = paragraph.add_run(earliest_match.group(1))
                run.font.color.rgb = RGBColor(0x05, 0x63, 0xC1)
                run.underline = True
            elif earliest_type == "image":
                # For MVP, add alt text placeholder
                alt_text = earliest_match.group(1) or "Image"
                run = paragraph.add_run(f"[{alt_text}]")
                run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

            remaining = remaining[earliest_match.end():]

    def save(self, output_path: Union[str, Path]):
        """Save the document to a file."""
        self.doc.save(str(output_path))


def convert_string(
    md_text: str,
    output_path: Optional[Union[str, Path]] = None,
    config: Optional[Config] = None,
) -> Document:
    """
    Convert Markdown string to Word document.

    Args:
        md_text: Markdown text to convert
        output_path: Optional path to save the document
        config: Optional configuration

    Returns:
        Document object
    """
    parser = MarkdownParser()
    converter = DocxConverter(config)

    elements = parser.parse_to_elements(md_text)
    converter.convert_elements(elements)

    if output_path:
        converter.save(output_path)

    return converter.doc


def convert_file(
    input_path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None,
    config: Optional[Config] = None,
) -> Path:
    """
    Convert Markdown file to Word document.

    Args:
        input_path: Path to Markdown file
        output_path: Optional path for output file
        config: Optional configuration

    Returns:
        Path to the output file
    """
    input_path = Path(input_path)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    # Detect encoding
    with open(input_path, "rb") as f:
        raw_data = f.read()

    import chardet
    detected = chardet.detect(raw_data)
    encoding = detected.get("encoding", "utf-8")

    with open(input_path, "r", encoding=encoding) as f:
        md_text = f.read()

    # Determine output path
    if output_path is None:
        output_path = input_path.with_suffix(".docx")
    else:
        output_path = Path(output_path)

    # Convert
    convert_string(md_text, output_path, config)

    return output_path
