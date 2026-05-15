"""Configuration management for md2docx."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class FontConfig:
    """Font configuration."""
    chinese: str = "宋体"
    english: str = "Arial"
    code: str = "Consolas"


@dataclass
class StyleConfig:
    """Style configuration."""
    font_size: int = 12
    line_spacing: float = 1.5
    paragraph_spacing: int = 8


@dataclass
class ImageConfig:
    """Image configuration."""
    max_width: int = 600
    auto_resize: bool = True
    download_remote: bool = False


@dataclass
class Config:
    """Main configuration."""
    fonts: FontConfig = field(default_factory=FontConfig)
    styles: StyleConfig = field(default_factory=StyleConfig)
    images: ImageConfig = field(default_factory=ImageConfig)

    @classmethod
    def from_file(cls, path: Path) -> "Config":
        """Load config from YAML file."""
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        config = cls()

        if "fonts" in data:
            config.fonts = FontConfig(**data["fonts"])
        if "styles" in data:
            config.styles = StyleConfig(**data["styles"])
        if "images" in data:
            config.images = ImageConfig(**data["images"])

        return config

    @classmethod
    def load(cls, config_path: Optional[Path] = None) -> "Config":
        """Load config from file or use defaults."""
        if config_path and config_path.exists():
            return cls.from_file(config_path)

        # Try project-level config
        for name in [".md2docx.yaml", ".md2docx.json"]:
            project_config = Path(name)
            if project_config.exists():
                return cls.from_file(project_config)

        # Try user-level config
        user_config = Path.home() / ".config" / "md2docx" / "config.yaml"
        if user_config.exists():
            return cls.from_file(user_config)

        return cls()
