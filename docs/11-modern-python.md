# 11. Modern Python by version

A cheat sheet of what each release lets you write. Agents should read `requires-python` and use **everything up to that version, and nothing newer**.

> Verified against the "What's New" pages up to 3.14. The 3.15 entries are PEPs accepted for 3.15; check [What's New in 3.15](https://docs.python.org/3.15/whatsnew/3.15.html) for the final list.

## 3.10 (EOL October 2026)

- `match` statement: structural pattern matching (PEP 634)
- `X | Y` unions in annotations and `isinstance` (PEP 604)
- `ParamSpec`, `TypeAlias`, `TypeGuard`
- Parenthesised context managers
- `zip(..., strict=True)`

## 3.11: the fast one

- Roughly 25% faster on average (the specialising adaptive interpreter)
- `ExceptionGroup` and `except*` (PEP 654); `err.add_note()`
- `asyncio.TaskGroup`, `asyncio.timeout()`
- `tomllib` in the standard library
- `typing.Self`, `LiteralString`, `Required`/`NotRequired`, `assert_never`, `reveal_type`
- Fine-grained error locations in tracebacks

## 3.12: generics get syntax

- `def f[T](x: T) -> T`, `class Box[T]`, `type Alias = ...` (PEP 695)
- f-strings may nest quotes and span lines (PEP 701)
- `@typing.override` (PEP 698)
- `itertools.batched`, `Path.walk()`
- `TypedDict` for `**kwargs` with `Unpack` (PEP 692)
- Per-interpreter GIL (C API)

## 3.13: the new REPL

- A new interactive REPL with colour, multi-line editing and history
- **Experimental** free-threaded build (`python3.13t`) and JIT
- `TypeIs` (PEP 742), `ReadOnly` for TypedDict (PEP 705), type parameter defaults (PEP 696)
- `@warnings.deprecated` (PEP 702)
- `copy.replace()`, `asyncio.Queue.shutdown()`
- Dead batteries removed (PEP 594: `cgi`, `telnetlib`, `imghdr`…)

## 3.14 (October 2025): current mainstream

- **Deferred evaluation of annotations** (PEP 649/749) and the `annotationlib` module. Forward references just work.
- **Template strings** `t"..."` (PEP 750), for safe SQL, HTML, shell and prompt templating
- **Free-threaded build officially supported** (PEP 779)
- **Multiple interpreters** in the standard library: `concurrent.interpreters`, `InterpreterPoolExecutor` (PEP 734)
- `except A, B:` without parentheses (PEP 758)
- `return`/`break`/`continue` in `finally` now warns (PEP 765)
- `compression.zstd` (PEP 784), `uuid.uuid7()`
- `python -m asyncio ps PID`, safe external debugger attach (PEP 768)
- Syntax highlighting in the REPL, colour in `unittest`, `argparse` and `json` output
- `tarfile` extraction defaults to the safe `"data"` filter

## 3.15 (October 2026): newest

- **Explicit lazy imports**: `lazy import json` (PEP 810)
- **UTF-8 mode on by default** (PEP 686): `open()` defaults to UTF-8 everywhere. Still pass `encoding=` explicitly in libraries that support older versions.
- **`profiling` package** with a statistical sampling profiler (PEP 799)
- **Unpacking in comprehensions**: `[*xs for xs in groups]` (PEP 798)
- `TypedDict` with `closed=True` / `extra_items=` (PEP 728)

## Upgrade playbook

```bash
uv python install 3.14
uv python pin 3.14
# bump requires-python and [tool.ruff] target-version
uv run ruff check --select UP --fix .     # rewrites old syntax for the new target
uv run mypy src tests
uv run pytest -W error::DeprecationWarning
```

Agents are good at this kind of mechanical migration. Hand one the playbook, one package at a time, with the rule "no behaviour changes, tests must stay green."
