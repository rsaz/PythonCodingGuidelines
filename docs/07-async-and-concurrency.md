# 7. Async & concurrency

**Rules:** CON-01 … CON-06

## Pick the model by workload (CON-04)

| Workload | Use | Notes |
|---|---|---|
| Many network calls (APIs, LLMs, DBs) | **asyncio** | One thread, thousands of concurrent waits |
| Blocking library you can't replace | `asyncio.to_thread(fn, ...)` or `ThreadPoolExecutor` | Keeps the event loop free |
| CPU-bound pure Python | `ProcessPoolExecutor`, or `InterpreterPoolExecutor` (3.14) | Real parallelism with the GIL |
| CPU-bound and parallel, shared memory | **free-threaded build** (`python3.14t`, officially supported since 3.14, PEP 779) | Check that your C extensions support it first |
| Numeric arrays | NumPy, Polars or PyArrow | They release the GIL internally |

**Free-threading in practice:** the no-GIL build is supported but not the default. Use it when profiling shows CPU-bound threads and your dependencies publish `cp314t` wheels. Code that was "thread-safe because of the GIL" (unguarded counters, check-then-act on dicts) needs real locks.

## Structured concurrency (CON-01)

```python
import asyncio

async def fetch_all(urls: Sequence[str]) -> list[bytes]:
    async with asyncio.TaskGroup() as tg:                 # 3.11+
        tasks = [tg.create_task(fetch(url)) for url in urls]
    return [t.result() for t in tasks]                     # all done, or all cancelled
```

- When any task fails, the group cancels its siblings and raises an `ExceptionGroup` (CON-06).
- Never call `asyncio.create_task(...)` without keeping a reference. The task can be garbage-collected mid-flight, and its exceptions vanish (`RUF006`).
- Prefer `TaskGroup` over `gather`. Use `gather(..., return_exceptions=True)` only when you really want results and errors mixed.

## Timeouts everywhere (CON-02)

```python
async with asyncio.timeout(10):                # 3.11+
    response = await client.get(url)

client = httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=3.0))
```

Every call that crosses a network has a timeout, whether it is HTTP, a database or an LLM API. The default in many libraries is "wait forever."

## Bounded fan-out (CON-05)

```python
async def fetch_all(urls: Iterable[str], *, limit: int = 20) -> list[bytes]:
    semaphore = asyncio.Semaphore(limit)

    async def bounded(url: str) -> bytes:
        async with semaphore:
            return await fetch(url)

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(bounded(u)) for u in urls]
    return [t.result() for t in tasks]
```

## Never block the loop (CON-03)

| Blocking (don't, inside `async def`) | Async alternative |
|---|---|
| `time.sleep(1)` | `await asyncio.sleep(1)` |
| `requests.get(url)` | `await httpx.AsyncClient().get(url)` |
| `open(p).read()` for large files | `await asyncio.to_thread(p.read_bytes)` or `anyio.Path` |
| `subprocess.run(...)` | `await asyncio.create_subprocess_exec(...)` |
| CPU-heavy loop | `await loop.run_in_executor(pool, fn)` |

Ruff's `ASYNC` rules catch most of these. Run with `PYTHONASYNCIODEBUG=1` in development to log slow callbacks.

## Cancellation is normal

```python
async def worker(queue: asyncio.Queue[Job]) -> None:
    while True:
        job = await queue.get()
        try:
            await process(job)
        except asyncio.CancelledError:
            await requeue(job)     # clean up...
            raise                  # ...and always re-raise
        finally:
            queue.task_done()
```

Never swallow `CancelledError`. Use `asyncio.Queue.shutdown()` (3.13+) for clean queue teardown.

## Useful extras

- **anyio**: a structured-concurrency API that runs on asyncio or trio. Good for libraries.
- **uvloop**: a faster event loop for servers.
- `python -m asyncio ps PID` / `pstree PID` (3.14): inspect the running tasks of a live process.
