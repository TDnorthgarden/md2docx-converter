"""Command-line interface for md2docx."""

import sys
from pathlib import Path
from typing import Optional

import click

from . import __version__
from .config import Config
from .converter import convert_file


@click.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.argument("output_file", type=click.Path(), required=False)
@click.option("-o", "--output", "output_opt", type=click.Path(),
              help="Output file path")
@click.option("-c", "--config", "config_path", type=click.Path(exists=True),
              help="Path to configuration file")
@click.option("-t", "--template", type=click.Path(exists=True),
              help="Path to Word template file (not yet implemented)")
@click.option("-v", "--verbose", is_flag=True,
              help="Enable verbose output")
@click.version_option(version=__version__, prog_name="md2docx")
def main(
    input_file: str,
    output_file: Optional[str],
    output_opt: Optional[str],
    config_path: Optional[str],
    template: Optional[str],
    verbose: bool,
):
    """Convert Markdown files to Word documents.

    INPUT_FILE is the path to the Markdown file to convert.
    OUTPUT_FILE is an optional path for the output Word document.
    """
    input_path = Path(input_file)

    # Determine output path (priority: -o > positional > default)
    if output_opt:
        out_path = Path(output_opt)
    elif output_file:
        out_path = Path(output_file)
    else:
        out_path = input_path.with_suffix(".docx")

    # Load configuration
    config = Config.load(Path(config_path) if config_path else None)

    if verbose:
        click.echo(f"Converting: {input_path}")
        click.echo(f"Output: {out_path}")
        click.echo(f"Font: {config.fonts.chinese} / {config.fonts.english}")

    try:
        result_path = convert_file(input_path, out_path, config)
        click.echo(f"Successfully converted to: {result_path}")
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error during conversion: {e}", err=True)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
