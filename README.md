<div align="center">

# Python Coding Guidelines

**Python written to be read by people and agents.**

[![CI](https://github.com/rsaz/PythonCodingGuidelines/actions/workflows/ci.yml/badge.svg)](https://github.com/rsaz/PythonCodingGuidelines/actions/workflows/ci.yml)
[![Site](https://github.com/rsaz/PythonCodingGuidelines/actions/workflows/pages.yml/badge.svg)](https://rsaz.github.io/PythonCodingGuidelines/)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776ab?logo=python&logoColor=white)](docs/11-modern-python.md)
[![Rules](https://img.shields.io/badge/rules-95-ffd43b)](docs/rules.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-2fbf71)](CONTRIBUTING.md)

**[Open the interactive site →](https://rsaz.github.io/PythonCodingGuidelines/)**

[Rules](docs/rules.md) · [Chapters](#the-guide) · [Templates](templates) · [AGENTS.md](templates/AGENTS.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

</div>

---

These are the rules, tools and practices for writing Python that people can read, machines can check, and AI agents can safely change. Every rule has a **stable ID**, a **level** (MUST / SHOULD / MAY) and the **tool that enforces it**. That way a reviewer can write "violates `ERR-02`", an agent can load the rules from [`rules.toml`](rules.toml), and CI can prove compliance.

> **This is a living document.** Contributions and challenges are welcome. Try to disprove a rule: if you can back a better practice with measurements or examples, open an issue.

## Use it in 60 seconds

**Humans:** open the **[interactive site](https://rsaz.github.io/PythonCodingGuidelines/)**. It has a live editor that shows rules being applied, a searchable rule explorer with links you can paste into reviews, side-by-side before and after examples, and a review checklist for AI-written code. Then read the [principles](docs/00-principles.md) and skim the [rule index](docs/rules.md).

**Your repo:** copy the templates and adapt them:

```bash
cp templates/pyproject.toml templates/.pre-commit-config.yaml templates/AGENTS.md  your-repo/
mkdir -p your-repo/.github/workflows && cp templates/.github/workflows/ci.yml your-repo/.github/workflows/
cd your-repo && uv sync && uv run pre-commit install
```

**AI agents:** read [`AGENTS.md`](templates/AGENTS.md) for the working rules and [`rules.toml`](rules.toml) for the rationale. [`llms.txt`](llms.txt) indexes everything.

## The guide

| # | Chapter | What's in it |
|---|---|---|
| 0 | [Principles](docs/00-principles.md) | Nine ideas the rules follow from; how to read rule levels |
| 1 | [Project & tooling](docs/01-project-and-tooling.md) | uv, pyproject.toml, src layout, Ruff, type checkers, pre-commit, PEP 723 scripts |
| 2 | [Style & naming](docs/02-style-and-naming.md) | The naming table, modern idioms, function design, imports |
| 3 | [Type hints](docs/03-type-hints.md) | PEP 695 generics, Protocols, `Any` alternatives, narrowing, lazy annotations |
| 4 | [Docstrings & comments](docs/04-docstrings-and-comments.md) | Google style without types, doctests, comments that explain why |
| 5 | [Data & API design](docs/05-data-and-api-design.md) | dataclass vs Pydantic vs TypedDict, parse-don't-validate, pure core |
| 6 | [Errors & logging](docs/06-errors-and-logging.md) | Narrow excepts, chaining, actionable messages, structured logs |
| 7 | [Async & concurrency](docs/07-async-and-concurrency.md) | TaskGroup, timeouts, free-threading, interpreters |
| 8 | [Testing](docs/08-testing.md) | pytest, fakes over mocks, Hypothesis, determinism, test integrity |
| 9 | [Security & supply chain](docs/09-security.md) | Secrets, injection, t-strings, slopsquatting, pip-audit |
| 10 | [Performance](docs/10-performance.md) | Profilers, data structures, engines, startup time |
| 11 | [Modern Python by version](docs/11-modern-python.md) | 3.10 → 3.15 cheat sheet and upgrade playbook |
| 12 | [**Agentic coding protocol**](docs/12-agentic-coding.md) | The read, plan, change, verify, report loop; reviewing AI-written code |
| 13 | [**Building AI systems in Python**](docs/13-building-ai-systems.md) | Structured output, tool design, MCP, retries, gates, evals, tracing |
| | [Rule index](docs/rules.md) | All 95 rules in one table (generated) |

## The rules at a glance

| Area | Highlights |
|---|---|
| **Tooling** | `uv` for everything, one `pyproject.toml`, a committed lockfile, Ruff for format and lint, one strict type checker |
| **Style** | `snake_case` / `PascalCase` / `UPPER_SNAKE: Final`; no `I`-prefixed interfaces; keyword-only flags; no dead code |
| **Types** | Annotate every public API; `list[int]` and `X \| None`; `def f[T]`; `Protocol` over ABC; no `Any`; every ignore has a code and a reason |
| **Data** | Frozen slotted dataclasses inside, Pydantic at the edges, `StrEnum`, `Decimal` money, aware datetimes |
| **Errors** | Never swallow; `raise ... from err`; messages carry the bad value and the fix; `logging` with lazy args |
| **Async** | `TaskGroup`, a timeout on every network call, never block the loop, bounded fan-out |
| **Tests** | pytest, AAA, fakes over mocks, Hypothesis, offline and deterministic, **never weaken a test to pass** |
| **Security** | No secrets in code, never execute model output, no `shell=True`, parameterised SQL, verify every new package |
| **Agents** | Read first, smallest diff, run the four gates, no new deps without asking, silence nothing, report honestly |

## Definition of done

Every change, whether written by a human or an agent, passes these gates in order:

```bash
uv run ruff format .
uv run ruff check --fix .
uv run mypy src tests
uv run pytest
```

The report then says which commands ran and what they returned. *"Should work"* is not a result.

## What's in this repository

```text
.
├── README.md                 # you are here
├── AGENTS.md                 # instructions for agents working on THIS repo
├── CLAUDE.md                 # imports AGENTS.md for Claude Code
├── llms.txt                  # machine-readable index (llmstxt.org)
├── rules.toml                # single source of truth: every rule, level, rationale, check
├── docs/                     # the guide, one chapter per file + generated rules.md
├── templates/                # drop-in pyproject.toml, pre-commit, CI, AGENTS.md
├── examples/inventory/       # a small package written to the rules, with tests
├── scripts/build.py          # rules.toml → docs/rules.md + site data (--check for CI)
├── site/index.html           # the interactive site, deployed to GitHub Pages
├── CONTRIBUTING.md           # how to propose and change rules
├── CHANGELOG.md              # what changed, by rule ID
└── .github/                  # CI, Pages deploy, issue forms, PR template
```

## The reference example

[`examples/inventory`](examples/inventory) is a small package that follows every rule it can. Its docstrings cite the rule IDs they demonstrate: frozen dataclasses, a `Protocol` repository with an in-memory fake, PEP 695 generics, `match` with `assert_never`, an exception hierarchy with actionable messages, and a pytest suite with fixtures, `parametrize`, Hypothesis and doctests.

```bash
cd examples/inventory && uv sync && uv run pytest --cov
```

## What changed from v1

The first version of this guide was written in 2023. This version keeps its intent (a readable, modern house style built on PEP 8) and updates the specifics:

| v1 | Now | Why |
|---|---|---|
| `myList`, `myTuple` (camelCase) | `user_ids`, `points` | PEP 8: snake_case for all variables. Name the contents, not the type. |
| `class IUser(ABC)` | `class User(Protocol)` | Structural typing; no Hungarian prefix |
| `Union[int, str]`, `CPU: number` | `int \| str`, `CPU_COUNT: Final = 8` | Modern syntax; `number` isn't a Python type |
| Docstrings with `Parameters:` and `a (int)` | Google `Args:` without types | The annotation is the source of truth |
| `pip install`, `venv`, PowerShell env scripts | `uv sync`, `uv run` | One cross-platform, reproducible tool |
| black + isort + flake8 | Ruff | One tool, much faster, more rules |
| `setup.py`, `setup.cfg`, `requirements.txt`, `pytest.ini`, `.pylintrc` | `pyproject.toml` + `uv.lock` | One config file, a real lockfile |
| Screenshots of code | Code blocks and a runnable example | Text can be copied, searched, diffed and read by agents |
| (none) | Rule IDs, `rules.toml`, `AGENTS.md`, agentic and AI-system chapters | Guidelines that agents can consume and CI can enforce |

## Contributing

Contributions are welcome, and disagreeing is contributing. These guidelines get better when people try to disprove them.

| You want to… | Go to |
|---|---|
| Challenge an existing rule | [Rule change issue](https://github.com/rsaz/PythonCodingGuidelines/issues/new?template=rule-change.yml) |
| Propose a new rule | [New rule issue](https://github.com/rsaz/PythonCodingGuidelines/issues/new?template=new-rule.yml) |
| Ask a question or float an idea | [Discussions](https://github.com/rsaz/PythonCodingGuidelines/discussions) |
| Fix a mistake or broken example | [Bug issue](https://github.com/rsaz/PythonCodingGuidelines/issues/new?template=bug.yml) or a pull request |
| Report a security problem | [Private advisory](https://github.com/rsaz/PythonCodingGuidelines/security/advisories/new) ([SECURITY.md](SECURITY.md)) |

Read [CONTRIBUTING.md](CONTRIBUTING.md) for how rules work and the PR checklist. In short: edit [`rules.toml`](rules.toml) and the matching chapter, run `uv run scripts/build.py`, and open a PR. CI checks the rest. Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE)
