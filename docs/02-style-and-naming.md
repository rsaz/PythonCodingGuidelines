# 2. Style & naming

**Rules:** STY-01 … STY-10. Formatting is not a style question: `ruff format` decides it. This chapter covers what a formatter can't.

## Naming conventions

| Kind | Convention | Example |
|---|---|---|
| Variable | `snake_case` | `first_name: str = "Akira"` |
| Collection variable | `snake_case`, plural noun | `user_ids: list[int] = [1, 2, 3]` |
| Mapping | `snake_case`, `value_by_key` | `price_by_sku: dict[str, Decimal] = {}` |
| Boolean | `is_`/`has_`/`can_`/`should_` prefix | `is_active: bool = True` |
| Constant (module level) | `UPPER_SNAKE_CASE` + `Final` | `MAX_RETRIES: Final = 3` |
| Function / method | `snake_case`, verb first | `def calculate_total(items: Iterable[Item]) -> Decimal:` |
| Class | `PascalCase`, noun | `class OrderRepository:` |
| Exception | `PascalCase`, ends in `Error` | `class PaymentDeclinedError(BillingError):` |
| Protocol (interface) | `PascalCase`, **no `I` prefix** | `class Repository(Protocol):` |
| Enum class / members | `PascalCase` / `UPPER_SNAKE_CASE` | `class Color(StrEnum): RED = "red"` |
| Type alias | `PascalCase` | `type JsonValue = dict[str, JsonValue] \| list[JsonValue] \| str \| int \| float \| bool \| None` |
| Type parameter | short `PascalCase` | `def first[T](xs: Sequence[T]) -> T:` |
| Module / package | short `snake_case` | `billing/invoices.py` |
| Private (internal) | leading `_` | `def _parse_header(raw: bytes) -> Header:` |
| Unused value | `_` | `for _ in range(3):` |

### What changed from the old guidance, and why

| Old | Now | Why |
|---|---|---|
| `myList: list[int]` | `user_ids: list[int]` | PEP 8 has no camelCase for any variable. Name the contents, not the container type. |
| `CPU: number = 8` | `CPU_COUNT: Final = 8` | `number` is not a Python type; `Final` makes the constant checkable. |
| `class IUser(ABC)` | `class User(Protocol)` | Structural typing: no inheritance needed, test fakes fit for free. No Hungarian notation. |
| `var: Union[int, str]` | `var: int \| str` | PEP 604, Python 3.10+. |
| `age: int = int(100)` | `age = 100` | A redundant cast and a redundant annotation. Annotate where inference fails or where it documents a public API. |
| `tuple[int]` for `(1, 2, 3)` | `tuple[int, ...]` | `tuple[int]` means a tuple of exactly one int. |

## Write it the modern way (STY-07)

```python
# Paths: pathlib, not os.path
config = Path("~/.config/app/settings.toml").expanduser()
data = tomllib.loads(config.read_text(encoding="utf-8"))

# Strings: f-strings, with = for debugging and format specs
debug_line = f"{elapsed=:.2f}"        # "elapsed=0.42" (not in log calls: ERR-06)
label = f"{count:,} items"               # "12,345 items"

# Dicts: merge with |
settings = defaults | overrides

# Structural pattern matching for shape-based dispatch
match event:
    case {"type": "click", "pos": (x, y)}:
        handle_click(x, y)
    case {"type": "key", "key": str(key)} if key.isprintable():
        handle_key(key)
    case _:
        log.warning("unhandled event %r", event)

# Walrus for assign-and-test
if (m := SKU_PATTERN.fullmatch(raw)) is None:
    msg = f"Invalid SKU {raw!r}: expected format 'ABC-123'"
    raise ValueError(msg)

# Chunking
for batch in itertools.batched(rows, 500):   # 3.12+
    db.insert_many(batch)

# Exceptions without parentheses (3.14+, PEP 758) when there's no `as`
try:
    connect()
except TimeoutError, ConnectionRefusedError:
    retry()
```

## Function design (STY-08, STY-09)

```python
# Avoid: positional booleans, many parameters, mutable default
def send(msg, urgent, retry, timeout, to=[]): ...

# Prefer: keyword-only flags, typed, a small parameter object when it grows
def send(
    message: Message,
    recipients: Sequence[Address],
    *,
    urgent: bool = False,
    timeout: float = 10.0,
) -> Receipt: ...
```

- Use `*` to make flags and options keyword-only. Use `/` for positional-only parameters when names are an implementation detail.
- More than ~5 parameters usually means a missing concept: introduce a dataclass.
- Return early instead of nesting. Each function does one thing at one level of abstraction.
- Aim for under ~40 lines per function and cyclomatic complexity under 10 (`C901`).

## Imports (STY-06)

```python
# Standard library
import logging
from collections.abc import Iterable
from pathlib import Path

# Third party
import httpx

# First party (absolute)
from my_package.models import Order
```

Ruff (`I`) sorts them. Never use `from x import *` or relative imports (`from ..models import Order`): absolute paths are greppable and survive file moves.

**Lazy imports (3.15+, PEP 810).** `lazy import pandas` defers loading until first use, which speeds up CLI startup without hiding imports inside functions. Prefer it over function-level imports once your minimum version allows it.

## Comments & dead code (STY-10)

- No commented-out code. Git remembers.
- `TODO` carries an owner or issue link: `# TODO(#482): drop after v2 migration`.
- No unused imports, variables or arguments. If a parameter is required by an interface, name it `_` or prefix it with `_`.
