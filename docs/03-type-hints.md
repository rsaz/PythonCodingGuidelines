# 3. Type hints

**Rules:** TYP-01 … TYP-10

Python remains dynamically typed at runtime: annotations don't stop `add(1, "2")` from running. A static checker run in CI is what turns them into guarantees. Strict typing pays off three ways:

1. **Bugs found before runtime.** `None` handling, wrong argument order, missing cases.
2. **Documentation that can't rot.** The signature is checked on every commit.
3. **A precise contract for agents.** A model calling `def reserve(sku: str, quantity: int, *, allow_partial: bool = False) -> Reservation` needs no guessing. With `def reserve(sku, qty, partial=False)` it has to guess.

## The modern syntax (TYP-02, TYP-03)

```python
from collections.abc import Callable, Iterable, Mapping, Sequence

# Builtin generics and | unions: no typing.List / Optional / Union
def load(paths: list[Path], *, encoding: str | None = None) -> dict[str, bytes]: ...

# PEP 695 generics (3.12+): no TypeVar boilerplate
def first[T](items: Sequence[T]) -> T:
    return items[0]

class Box[T]:
    def __init__(self, item: T) -> None:
        self.item = item

def largest[T: (int, float)](xs: Iterable[T]) -> T: ...   # constrained
def describe[T: Sized](x: T) -> str: ...                  # bounded

# Type parameter defaults (3.13+, PEP 696)
class Response[T = bytes]: ...

# Type aliases with the `type` statement (lazy, so recursion works)
type JsonValue = str | int | float | bool | None | list[JsonValue] | dict[str, JsonValue]
type Handler[E] = Callable[[E], Awaitable[None]]
```

## Accept abstract, return concrete (TYP-04)

```python
# Parameters: the least you need (Iterable < Collection < Sequence < list)
def total(prices: Iterable[Decimal]) -> Decimal: ...
def lookup(table: Mapping[str, int], key: str) -> int: ...

# Return values: what you actually built, so callers get the full API
def parse_rows(text: str) -> list[Row]: ...
```

Import abstract types from `collections.abc`, not `typing`.

## Avoid `Any` (TYP-05)

| Instead of `Any`, when you mean… | Use |
|---|---|
| "any value, I won't touch it" | `object` |
| "anything with a `.read()` method" | a `Protocol` |
| "the same type in and out" | a type parameter: `def f[T](x: T) -> T` |
| "a dict with known keys" (JSON, kwargs) | `TypedDict` |
| "arbitrary JSON" | a recursive `type JsonValue = ...` alias |
| "a callable with these args" | `Callable[[int, str], bool]`, or a `Protocol` with `__call__` for keyword args |

## Protocols over ABCs (TYP-07)

```python
from typing import Protocol, runtime_checkable

class Clock(Protocol):
    def now(self) -> datetime: ...

class SystemClock:                      # no inheritance needed
    def now(self) -> datetime:
        return datetime.now(UTC)

class FrozenClock:                      # a test fake, also a Clock
    def __init__(self, at: datetime) -> None:
        self._at = at
    def now(self) -> datetime:
        return self._at

def is_expired(token: Token, clock: Clock) -> bool:
    return token.expires_at <= clock.now()
```

Use an `ABC` only when you need to share implementation and force subclasses to implement methods. Even then, consider composition first.

## Intent markers (TYP-08)

```python
from typing import Final, Literal, Self, override, TypedDict, NotRequired, ReadOnly
from warnings import deprecated

API_VERSION: Final = "2026-01"                     # cannot be reassigned

type Mode = Literal["r", "w", "a"]                  # closed set of literals

class Builder:
    def with_name(self, name: str) -> Self: ...     # fluent APIs and subclasses

class CachedRepo(Repo):
    @override                                       # error if Repo has no .get
    def get(self, key: str) -> Item | None: ...

class Movie(TypedDict):
    title: ReadOnly[str]                            # 3.13+
    year: NotRequired[int]

@deprecated("Use fetch_v2(); removed in 3.0")       # 3.13+, PEP 702
def fetch() -> bytes: ...
```

## Narrowing, not casting (TYP-09)

```python
from typing import TypeIs, assert_never

def is_str_list(val: list[object]) -> TypeIs[list[str]]:   # 3.13+, PEP 742
    return all(isinstance(x, str) for x in val)

def area(shape: Circle | Square) -> float:
    match shape:
        case Circle(radius=r):
            return math.pi * r**2
        case Square(side=s):
            return s * s
        case _:
            assert_never(shape)     # adding Triangle without a case becomes a type error
```

`typing.cast` is an unchecked assertion. Use it only at true boundaries (an untyped library) and leave a comment.

## Suppressions (TYP-06)

```python
# Bad: hides this error and every future one on the line
result = lib.call(x)  # type: ignore

# Good: one specific code, plus why
result = lib.call(x)  # type: ignore[arg-type]  # lib's stub says int, accepts str; upstream #482
```

mypy's `warn_unused_ignores` (part of `--strict`) flags suppressions that are no longer needed.

## Annotations are lazy from 3.14 (PEP 649 / 749)

Since Python 3.14, annotations are evaluated only when something asks for them (through `annotationlib`). So:

- `from __future__ import annotations` is no longer needed on 3.14+, and forward references just work.
- Libraries that read annotations at runtime (Pydantic, dataclasses, FastAPI) handle this already. If you write such code yourself, use `annotationlib.get_annotations()` and not `__annotations__`.

## Gradual adoption on an old codebase

1. Turn on the checker with default settings and fix or baseline the errors.
2. Type new and changed code fully; let `ruff ANN` enforce it on touched files.
3. Turn strict on per module (`[[tool.mypy.overrides]] module = "pkg.core.*"  strict = true`) and expand.
4. Agents are good at mechanical typing work. Give them one module at a time, with "no `Any`, no `cast`, no new ignores" as constraints.
