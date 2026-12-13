# inventory: a reference package

A small package written to the guidelines, with every rule it demonstrates tagged by ID in its docstrings (for example `DAT-01`, `TYP-07`). Read it top-down:

| File | What it shows |
|---|---|
| `src/inventory/models.py` | Frozen, slotted, keyword-only dataclasses; `StrEnum`; `Decimal` money; validation errors that say how to fix the input |
| `src/inventory/errors.py` | A small exception hierarchy that carries the data callers need |
| `src/inventory/repository.py` | A `Protocol` port and an in-memory adapter that doubles as a test fake |
| `src/inventory/service.py` | Injected dependencies, PEP 695 generics, keyword-only flags, `match` with `assert_never`, lazy logging |
| `tests/` | pytest with fixtures, `parametrize`, a Hypothesis property test and doctests |

## Run it

```bash
cd examples/inventory
uv sync                          # creates .venv from pyproject + uv.lock
uv run ruff format --check .
uv run ruff check .
uv run mypy src tests
uv run pytest --cov
```
