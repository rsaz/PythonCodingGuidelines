# 10. Performance

**Rules:** PRF-01 … PRF-04

## Measure first (PRF-01)

| Tool | Use it for |
|---|---|
| `python -X importtime -c "import pkg"` | Slow startup / imports |
| `cProfile` + `snakeviz` | Deterministic function-level profile |
| `python -m profiling.sampling` (3.15, PEP 799) | Low-overhead sampling profiler in the standard library |
| `py-spy top --pid N` | Profile a live process without restarting it |
| **Scalene** | CPU + memory + GPU, line by line |
| `tracemalloc`, **memray** | Memory growth and leaks |
| `pytest-benchmark`, `pyperf` | Benchmarks you can trust and compare |

Optimise the hot path the profiler shows you, then measure again.

## The usual wins

```python
# Membership: O(1) with set/dict, O(n) with list (PRF-02)
allowed = {"a", "b", "c"}
if user.role in allowed: ...

# Queues: deque, not list.pop(0)
from collections import deque
q: deque[Job] = deque()
q.append(job); q.popleft()

# Counting and grouping
from collections import Counter, defaultdict
Counter(words).most_common(10)

# Build strings with join, not += in a loop
csv_line = ",".join(fields)

# Stream instead of materialise (PRF-03)
total = sum(row.amount for row in read_rows(path))      # constant memory
for chunk in itertools.batched(read_rows(path), 1_000):
    db.insert_many(chunk)

# Cache pure functions (PRF-04)
@functools.cache
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```

`@cache` on a method keeps every `self` alive forever (`B019`). Cache a module-level function instead, or use `functools.cached_property`.

## Use the right engine

| Data | Use |
|---|---|
| Tabular analytics | **Polars** (lazy, multi-core) or **DuckDB** (SQL over files and DataFrames) |
| Arrays and maths | **NumPy** |
| JSON at high volume | **orjson** / **msgspec** |
| Hot pure-Python loops | **Cython**, **mypyc**, or a Rust extension via **PyO3**/**maturin** |

## The interpreter keeps getting faster

Each release since 3.11 has been faster for ordinary code, and upgrading is the cheapest optimisation there is. 3.13 added an experimental JIT (`PYTHON_JIT=1`) that is still maturing; benchmark your workload before relying on it. The free-threaded build (see [chapter 7](07-async-and-concurrency.md)) gives true thread parallelism for CPU-bound code.

## Startup time

For CLIs and serverless functions, import time dominates. Measure with `-X importtime`. Defer heavy imports with `lazy import` (3.15, PEP 810), or move them into the function that needs them on older versions.
