# AGENTS.md

Instructions for AI coding agents (and a quick reference for humans) working in this Python repository.
Based on the Python Coding Guidelines; rule IDs such as `TYP-05` link to the full rationale in `rules.toml`.
**Local conventions in this repo override anything below.**

## Commands

```bash
uv sync                               # install exactly what uv.lock says
uv run ruff format .                  # format
uv run ruff check --fix .             # lint + safe autofixes
uv run mypy src tests                 # type-check (strict)
uv run pytest -x -q                   # tests, stop at first failure
uv run pytest --cov                   # tests + branch coverage gate
uv run pytest tests/test_x.py::test_y # one test
```

## Definition of done (run in this order, all must pass)

1. `uv run ruff format .`
2. `uv run ruff check --fix .` and then no remaining errors
3. `uv run mypy src tests` with zero errors
4. `uv run pytest`: everything green, including the new test for your change
5. Report: what changed, the commands you ran and their results, and anything you did not verify.

Never say "should work". Say what you ran.

## Hard rules (MUST)

- **Read before writing.** Look at neighbouring code, `pyproject.toml` and existing tests, and follow their patterns. (AGT-01)
- **Smallest diff.** No drive-by reformatting, renames or refactors outside the task. (AGT-05)
- **No new dependencies** without asking. Prefer the standard library. Before proposing a package, confirm it exists on PyPI and is the one you mean. (AGT-04, SEC-05)
- **No invented APIs.** Check the installed version (`uv pip show pkg`, read the source in `.venv`) before using an unfamiliar call. (AGT-03)
- **Silence nothing.** No blanket `# noqa`, `# type: ignore`, `pytest.skip`, or `except Exception: pass` added to get green. A needed suppression names a code and a reason: `# type: ignore[arg-type]  # stub bug, see #123`. (AGT-06, TYP-06)
- **Never weaken, skip or delete a test** to make a change pass. (TST-07)
- **Test first for bugs.** Write the failing test, watch it fail, then fix. (AGT-10, TST-03)
- **No secrets** in code, tests, logs or output. (SEC-01)
- **Never execute model or user input**: no `eval`, `exec`, `pickle.load`, `shell=True`. (SEC-02, SEC-03)
- **Ask first** before destructive or outward-facing actions: deleting data, force-push, publishing, calling production services. (AGT-09)

## Python style (enforced by tooling, listed so you write it right the first time)

- Python `>=3.12` (see `requires-python`). Use modern syntax: `list[int]`, `X | None`, `def f[T](x: T) -> T`, `type Alias = ...`, `match`.
- Type every public signature. No `Any` (use `object`, a `Protocol` or a `TypedDict`). Interfaces are `Protocol`s, not `IFoo(ABC)`.
- Naming: `snake_case` functions, variables and modules; `PascalCase` classes; `UPPER_SNAKE` constants typed `Final`. No `I` prefixes, no type names in variable names.
- Data: `@dataclass(frozen=True, slots=True, kw_only=True)` inside; Pydantic models at I/O boundaries; `StrEnum` or `Literal` for closed sets; `Decimal` for money; timezone-aware `datetime`.
- Errors: catch narrow exceptions, `raise ... from err`, messages that include the bad value and how to fix it. Package errors subclass one base error.
- Logging: `log = logging.getLogger(__name__)`; `log.info("saved %s", key)`. No `print`, no f-strings in log calls.
- Async: `asyncio.TaskGroup`, never bare `create_task`. Every network call has a timeout. Nothing blocking inside `async def`.
- Docstrings: Google style (`Args:`, `Returns:`, `Raises:`), no types repeated inside them, and a summary line in the imperative mood.
- Paths: `pathlib.Path`. Strings: f-strings. Imports: absolute, never `*`.

## Tests

- `tests/` mirrors `src/<pkg>/`. Name tests `test_<unit>_<behaviour>`. Arrange / Act / Assert.
- Prefer in-memory fakes that implement the `Protocol` over `unittest.mock`. Mock only at process boundaries (HTTP, clock, filesystem).
- Use `pytest.mark.parametrize` for case tables and Hypothesis for invariants.
- Tests are offline and deterministic: use `tmp_path`, inject the clock and randomness, no real network.

## Project map

<!-- Fill in. Agents read this first; keep it short and current. -->
- `src/<pkg>/`: package code. The public API is what `__init__.py` re-exports.
- `tests/`: pytest suite.
- `pyproject.toml`: metadata, dependencies and all tool configuration.
- Ask before touching: `migrations/`, `.github/workflows/`, anything under `deploy/`.
