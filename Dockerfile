FROM python:3.11-slim

LABEL maintainer="md2docx contributors"
LABEL description="Convert Markdown files to Word documents"

# Set working directory
WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY src/ src/

# Install the package
RUN pip install --no-cache-dir -e .

# Create volume mount point for documents
VOLUME ["/docs"]

# Set entrypoint
ENTRYPOINT ["md2docx"]

# Default command shows help
CMD ["--help"]
