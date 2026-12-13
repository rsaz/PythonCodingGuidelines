# Changelog

All notable changes to the guidelines are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Rule IDs are permanent, so entries cite them.

## [Unreleased]

### Added
- Open-source contributor files: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, issue forms, pull request template, `CODEOWNERS`, Dependabot for GitHub Actions, `.editorconfig`
- Site redesign: animated rules-in-action editor, rule detail panel with shareable links (`#ERR-02`), before-and-after gallery, interactive review checklist
- GitHub Pages deployment of `site/` at https://rsaz.github.io/PythonCodingGuidelines/
- Linting of `scripts/` in CI

## [2.0.0] - 2026-12-13

### Added
- `rules.toml`: 95 rules with stable IDs, MUST/SHOULD/MAY levels, rationale and enforcement
- 14 chapters in `docs/`, including the agentic coding protocol (`AGT-*`) and building AI systems in Python (`AIS-*`)
- Drop-in `templates/`: `pyproject.toml`, `.pre-commit-config.yaml`, CI workflow, `AGENTS.md`
- `examples/inventory`: a typed reference package with tests
- `scripts/build.py`: generates `docs/rules.md` and the site data, and validates rule references
- `llms.txt`, `AGENTS.md`, `CLAUDE.md`

### Changed
- snake_case for all variable names (was camelCase for lists and tuples)
- `Protocol` for interfaces (was `IUser(ABC)`)
- Google docstrings use `Args:` without types (was `Parameters:` with types)
- Ruff replaces black, isort and flake8; uv replaces pip, venv and the PowerShell scripts; `pyproject.toml` replaces `setup.py`, `setup.cfg` and `requirements.txt`

### Removed
- Code screenshots in `assets/`, replaced with text code blocks

## [1.0.0] - 2023

- Initial proposal: naming conventions, Google docstrings, type hinting, pre-commit, pytest and project structure.

[Unreleased]: https://github.com/rsaz/PythonCodingGuidelines/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/rsaz/PythonCodingGuidelines/releases/tag/v2.0.0
