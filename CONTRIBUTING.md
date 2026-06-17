# Contributing to Market Research Agent

Thank you for your interest in contributing! This document provides guidelines
for contributing to this project.

## Development Setup

### Prerequisites

- Python 3.13+
- Docker (for local container testing)
- Azure Developer CLI (`azd`) with `microsoft.foundry` extension
- An Azure subscription with AI Foundry access

### Local Development

```bash
# Clone the repo
git clone https://github.com/ericchansen/market-research.git
cd market-research

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Run tests
pytest

# Run linter
ruff check .

# Run type checker
mypy src/
```

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes with clear, descriptive commits
3. Ensure all tests pass and linting is clean
4. Submit a PR with a clear description of the changes

### Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` — new feature
- `fix:` — bug fix
- `docs:` — documentation changes
- `refactor:` — code refactoring
- `test:` — adding or updating tests
- `chore:` — maintenance tasks

## Coding Standards

- Follow PEP 8 (enforced by ruff)
- Use type hints for all function signatures
- Write docstrings for public functions and classes
- Keep functions focused and small

## Reporting Issues

Use GitHub Issues to report bugs or request features. Please include:

- A clear description of the issue
- Steps to reproduce (for bugs)
- Expected vs. actual behavior
- Environment details (OS, Python version)
