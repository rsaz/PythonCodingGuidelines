# 1. Project & tooling

**Rules:** ENV-01 … ENV-10

## The 2026 toolchain in one table

| Job | Use | Replaces |
|---|---|---|
| Python versions, venvs, dependencies, lockfile, running tools | **uv** | pyenv, venv, virtualenv, pip, pip-tools, pipx, poetry |
| Formatting | **ruff format** | black |
| Linting and import sorting | **ruff check** | flake8 + 30 plugins, isort, pyupgrade, pydocstyle, autoflake |
| Type checking | **mypy --strict** or **pyright**/**basedpyright** (strict). Watch **ty** and **pyrefly** | n/a |
| Tests | **pytest**, with pytest-cov, Hypothesis and pytest-randomly | unittest, nose |
| Git hooks | **pre-commit** (or the faster drop-in **prek**) | ad-hoc scripts |
| Build backend | **uv_build** (or hatchling) | setuptools + setup.py |
| Vulnerability audit | **pip-audit** | safety |
| Project configuration | **pyproject.toml** only | setup.py, setup.cfg, requirements.txt, tox.ini, .pylintrc, pytest.ini |

> **Why one tool family?** Fewer configuration files, one mental model and checks that run in milliseconds. Speed is a feature: agents run the lint/type/test loop after every edit, so a 10x faster loop means 10x more verification for the same budget.

**Which type checker?** For a CI gate, use the mature ones: mypy if you want the reference implementation and its plugin ecosystem (Django, Pydantic), or pyright/basedpyright for speed and the best editor experience. ty (Astral) and pyrefly (Meta) are Rust-based checkers that are much faster. Try them in your editor, and adopt them as the gate once they handle your codebase without false positives. **Pick exactly one checker as the gate.** Two checkers that disagree generate noise, not safety.

## Start a project

```bash
uv init --package my-package    # src/ layout, pyproject.toml, .python-version
cd my-package
uv python pin 3.14              # writes .python-version (ENV-02)
uv add httpx pydantic           # runtime deps -> [project.dependencies]
uv add --dev ruff mypy pytest pytest-cov hypothesis pre-commit   # -> [dependency-groups] (ENV-06)
uv run pre-commit install
```

Then copy the drop-in files from [`templates/`](../templates):

- [`pyproject.toml`](../templates/pyproject.toml): tool configuration (Ruff `ALL` with justified ignores, strict mypy, pytest and coverage)
- [`.pre-commit-config.yaml`](../templates/.pre-commit-config.yaml)
- [`.github/workflows/ci.yml`](../templates/.github/workflows/ci.yml)
- [`AGENTS.md`](../templates/AGENTS.md)

## Layout (ENV-05)

```text
my-package/
├── .github/workflows/ci.yml
├── .pre-commit-config.yaml
├── .python-version            # interpreter for this repo (ENV-02)
├── AGENTS.md                  # instructions for coding agents (ENV-10)
├── README.md
├── pyproject.toml             # the ONLY config file (ENV-01)
├── uv.lock                    # committed (ENV-03)
├── src/
│   └── my_package/
│       ├── __init__.py        # public API re-exports + __all__
│       ├── py.typed           # PEP 561 marker (TYP-10)
│       ├── models.py
│       ├── service.py
│       └── cli.py
└── tests/
    ├── conftest.py
    ├── test_models.py         # mirrors src/my_package/models.py
    └── test_service.py
```

**Why `src/`?** With a flat layout, `import my_package` in tests silently picks up the working directory instead of the installed package. With `src/`, tests exercise what users actually install.

## Which Python version?

| You are building | `requires-python` | Notes |
|---|---|---|
| An application or service | `>=3.14` (or 3.15 once your dependencies support it) | You control the runtime, so take the speed and syntax. |
| A library | the oldest **non-EOL** version | As of December 2026 that is 3.11 (3.10 reached end of life in October 2026). Test every supported version in CI. |
| Anything new | at least **3.12** | PEP 695 generics and the `type` statement are worth it. |

Check [devguide.python.org/versions](https://devguide.python.org/versions/) for support dates.

## Daily commands

```bash
uv sync                      # make .venv match uv.lock exactly
uv run pytest                # run anything inside the project env, no activation
uv add 'httpx>=0.28'         # add a dependency and update the lock
uv lock --upgrade-package httpx
uvx ruff check .             # run a tool once without installing it
uv run --with ipython ipython  # temporary extra package
uv build && uv publish       # build an sdist + wheel and upload
```

### Single-file scripts (PEP 723)

For scripts that don't need a project, declare dependencies inline. `uv run script.py` builds an isolated environment on the fly.

```python
# /// script
# requires-python = ">=3.13"
# dependencies = ["httpx>=0.28", "rich>=13"]
# ///
import httpx
from rich import print

print(httpx.get("https://peps.python.org/api/peps.json", timeout=10).json()["8"])
```

This format is very good for agents: the script carries its own environment, so "works on my machine" goes away.

## Configuration: everything in pyproject.toml

Use one file. Tools that still need their own file (pre-commit, CI) are the exception. See the commented [template](../templates/pyproject.toml); the important choices are:

- `select = ["ALL"]` in Ruff with a **short, commented** ignore list. Opting out deliberately is better than opting in to whatever you remembered.
- `strict = true` in mypy, with `ignore-without-code` so every suppression is specific (TYP-06).
- `filterwarnings = ["error"]` in pytest, so deprecations break the build before they break production.
- `--doctest-modules`, so docstring examples are tested (DOC-05).

## AGENTS.md (ENV-10)

`AGENTS.md` at the repo root is the open convention coding agents read for project instructions: Claude Code, Codex, Cursor, Copilot, Gemini CLI, Jules and others. (Claude Code reads `CLAUDE.md`, which can import it with one line: `@AGENTS.md`.) A good one is:

- **Runnable**: exact commands for setup, format, lint, type-check and test.
- **Specific**: "Use `Decimal` for money," not "write good code."
- **Short**: aim for under 150 lines. Agents load it on every task, and padding dilutes the rules that matter.
- **Bounded**: say what not to touch and what needs approval.

Start from [`templates/AGENTS.md`](../templates/AGENTS.md).

## Migrating an old project

| From | To | How |
|---|---|---|
| `requirements.txt` | `pyproject.toml` + `uv.lock` | `uv init --bare`, then `uv add -r requirements.txt` |
| `setup.py` / `setup.cfg` | `[project]` table | Move the metadata by hand; delete both files |
| black + isort + flake8 | Ruff | `ruff check --fix` and `ruff format` produce near-identical output; drop the old configs |
| `pylintrc`, `pytest.ini`, `tox.ini` | `[tool.*]` sections | Move the settings into pyproject.toml |
| `typing.List`, `Optional` | `list`, `X \| None` | `ruff check --select UP --fix` |
| A PowerShell or bash env script | `uv sync` / `uv run` | Delete the scripts |
