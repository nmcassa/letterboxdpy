# Development Guide

This guide covers setting up your development environment, running tests, linting, building documentation, and contributing to `letterboxdpy`.

---

## Environment Setup

`letterboxdpy` requires **Python 3.10 or higher** and uses [uv](https://docs.astral.sh/uv/getting-started/installation/) with the `uv_build` backend for packaging and dependency management.

Clone the repository and install all development dependencies:

```bash
git clone https://github.com/nmcassa/letterboxdpy.git
cd letterboxdpy

# Create .venv with the dev tools plus the docs and examples extras
uv sync --all-extras
```

---

## Code Quality & Linting

This project uses [Ruff](https://docs.astral.sh/ruff/) for fast Python linting and formatting.

```bash
# Check for lint issues
uv run ruff check .

# Automatically fix fixable issues
uv run ruff check --fix .

# Format code
uv run ruff format .
```

### Type Checking (`ty`)

`letterboxdpy` ships a PEP 561 `py.typed` marker and `TypedDict` definitions in `letterboxdpy/types.py`. CI verifies the entire package with Astral's [ty](https://docs.astral.sh/ty/) type checker:

```bash
uv run --with ty ty check letterboxdpy/
```

---

## Testing

The test suite separates fast, deterministic offline unit tests from live external network tests against Letterboxd (marked as `smoke`).

### Run Offline Unit Tests (Default)

Executes parser and model tests in ~0.5 seconds without any external network calls:

```bash
uv run pytest
```

### Run Live Network Tests (Smoke Marker)

Executes integration tests directly against live Letterboxd endpoints:

```bash
uv run pytest -m smoke
```

### Run All Tests

```bash
uv run pytest -m "smoke or not smoke"
```

!!! note
    Tests that require an authenticated Letterboxd session (e.g. `test_auth.py`) are automatically skipped if no valid `.cookie` file is present. This ensures the suite runs cleanly in CI environments without credentials.

---

## Documentation

The documentation site is built with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and [mkdocstrings](https://mkdocstrings.github.io/).

### Local Preview

To preview the documentation locally with hot-reloading:

```bash
uv run mkdocs serve
```

Open `http://127.0.0.1:8000` in your browser.

### Strict Verification

To verify that all cross-references, docstrings, and navigation links build without warnings:

```bash
uv run mkdocs build --strict
```

---

## Pre-commit Hooks

Pre-commit hooks automatically check linting rules with Ruff and validate commit title length before each commit:

- **Ruff & Ruff-Format:** Runs on commit to verify and auto-format staged files.
- **Commit Title:** Validates that the first line of the commit message follows [Conventional Commits](https://www.conventionalcommits.org/) (`feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert`) and is at or under **62 characters** (checked on `commit-msg`).

```bash
# Install hooks for both pre-commit and commit-msg stages
uv run pre-commit install --hook-type pre-commit --hook-type commit-msg

# Run manually against all files
uv run pre-commit run --all-files
```

---

## CI / CD Pipeline

GitHub Actions automatically runs on every push and pull request against the `main` branch:

1. **PR Title Check:** Validates that pull request titles follow the Conventional Commits specification.
2. **Lint, Type Check & Test:** Validates formatting with Ruff, runs `ty check letterboxdpy/` across all modules, and executes the pytest offline test suite across all supported Python versions (3.10, 3.11, 3.12, 3.13, 3.14).
3. **Verify Docs:** Runs `mkdocs build --strict` to ensure zero broken links or documentation errors.
4. **Deploy Docs:** Builds and deploys the site to GitHub Pages on every push to `main`.
5. **Release Please:** Evaluates Conventional Commits on `main` and maintains a single Release PR that updates `pyproject.toml`, `.release-please-manifest.json`, and `CHANGELOG.md`.
6. **Publish to PyPI:** Runs automatically via `workflow_call` when a Release PR is merged (or when a GitHub Release is published manually).

