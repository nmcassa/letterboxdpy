# Contributing Guidelines

Thank you for contributing to letterboxdpy! Please follow these guidelines to keep the codebase clean, consistent, and maintainable.

## Branch Strategy

We follow a structured branch workflow:

- **`develop`**: Main integration branch for active development and pull requests.
- **`staging`**: Pre-release testing branch, merged from `develop`.
- **`main`**: Production-ready release branch, tagged for PyPI releases.

Please submit all pull requests to `main`. Pull requests are **squash-merged** using the validated PR title as the commit message on `main` so `release-please` always reads the exact Conventional Commit header.

## Development Setup

See the [Development Guide](docs/development.md) for environment setup, linting, and testing. Always ensure offline unit tests and Ruff checks pass before creating a pull request.

## Commit Message Guidelines

To maintain clean and readable git logs, all commits must adhere to the following rules:

- **Length Limit:** Keep the commit title (first line) at or under **62 characters**. This is enforced automatically via a pre-commit `commit-msg` hook.
- **Commit Type Prefix:** Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification using standard prefixes:
  - `feat:` for new features or user-facing additions.
  - `fix:` for bug fixes.
  - `docs:` for documentation updates.
  - `style:` for code style, formatting, and cleanup without behavior changes.
  - `refactor:` for code restructuring without changing external behavior.
  - `perf:` for performance optimizations.
  - `test:` for adding or updating tests.
  - `ci:` for CI/CD workflow and tooling changes.
  - `chore:` for dependency bumps and maintenance.
- **Examples Scope:** Use `chore(examples):` or `docs(examples):` instead of `feat:` for changes restricted to `examples/`, so they do not trigger a library version bump.
- **No Emojis:** Do not use emojis in commit titles, commit messages, or pull request descriptions.
- **Commit Body:** Place detailed technical rationale, bullet points, or issue references in the commit body after a blank line.

## Releases & Versioning

Releases and version bumps are automated with [release-please](https://github.com/googleapis/release-please) using Conventional Commits:

- `fix:` triggers a **patch** bump (`x.y.Z`).
- `feat:` triggers a **minor** bump (`x.Y.0`).
- `feat!:` or a `BREAKING CHANGE:` footer triggers a **major** bump (`X.0.0`).
- `perf:` is included in the changelog without forcing a bump on its own.
- `docs:`, `style:`, `refactor:`, `test:`, `ci:`, and `chore:` do not bump the version and are hidden from the changelog.

Pushes to `main` never publish directly to PyPI. Instead, `release-please` opens and maintains a single Release PR that updates `pyproject.toml`, `.release-please-manifest.json`, and `CHANGELOG.md`. Merging that PR creates the git tag and GitHub Release and triggers PyPI publishing automatically. Do not bump the version manually in feature or fix PRs.
