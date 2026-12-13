# AGENTS.md

Instructions for AI agents working on **this repository**, which holds the guidelines themselves.
(The drop-in file for *other* Python projects is [`templates/AGENTS.md`](templates/AGENTS.md).)

## What lives where

- `rules.toml`: **single source of truth** for rules. Edit rules here first.
- `docs/NN-*.md`: one chapter per area. Rule IDs in prose must exist in `rules.toml`.
- `docs/rules.md` and the JSON blocks in `site/index.html` are **generated**. Never edit them by hand.
- `templates/`: drop-in files for other projects. Keep them working and minimal.
- `examples/inventory/`: a reference package. It must pass its own gates.

## Commands

```bash
uv run scripts/build.py            # regenerate docs/rules.md and the site data
uv run scripts/build.py --check    # CI: fail if generated files are stale

cd examples/inventory
uv sync
uv run ruff format --check . && uv run ruff check . && uv run mypy src tests && uv run pytest --cov
```

## Rules for changes

- Rule IDs are permanent: never renumber or reuse one. Add new rules at the end of their area.
- Every rule names a `check`: a tool and rule code, or `review`.
- Claims about Python versions, PEPs and tools must be verifiable. Link the PEP or the docs, and don't state a version feature you haven't checked.
- Code in docs follows the rules it sits next to (no f-strings in log calls, no bare except, and so on).
- Plain, direct English. Sentence-case headings.
