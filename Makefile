.PHONY: help install install-deps test test-cov clean docker docker-run

PYTHON ?= python3
DOCKER_IMAGE ?= md2docx
DOCKER_TAG ?= latest

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install-deps: ## Install system dependencies (requires sudo)
	sudo apt-get install -y python3-docx python3-click python3-yaml python3-markdown python3-chardet

install: ## Install the package (copy to system)
	sudo cp -r src/md2docx /usr/lib/python3/dist-packages/
	sudo mkdir -p /usr/local/bin
	sudo cp bin/md2docx /usr/local/bin/
	sudo chmod +x /usr/local/bin/md2docx

test: ## Run tests
	$(PYTHON) -m pytest tests/ -v --tb=short

test-cov: ## Run tests with coverage
	$(PYTHON) -m pytest tests/ -v --cov=md2docx --cov-report=html

clean: ## Clean up generated files
	rm -rf build/ dist/ *.egg-info __pycache__ .pytest_cache htmlcov .coverage
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .venv

docker: ## Build Docker image
	docker build -t $(DOCKER_IMAGE):$(DOCKER_TAG) .

docker-run: ## Run Docker container (example: make docker-run ARGS="/docs/input.md")
	docker run --rm -v $(PWD)/docs:/docs $(DOCKER_IMAGE):$(DOCKER_TAG) $(ARGS)

convert: ## Convert a file (example: make convert INPUT=tests/fixtures/sample.md)
	$(PYTHON) -m md2docx $(INPUT)
