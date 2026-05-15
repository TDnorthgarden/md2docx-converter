"""md2docx - Convert Markdown files to Word documents."""

__version__ = "0.1.0"

from .converter import convert_file, convert_string
from .config import Config

__all__ = ["convert_file", "convert_string", "Config"]
