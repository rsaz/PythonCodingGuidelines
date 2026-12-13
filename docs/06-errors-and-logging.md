# 6. Errors & logging

**Rules:** ERR-01 … ERR-08

## Catch narrowly, re-raise with context (ERR-01, ERR-02)

```python
# Bad: hides every bug, including the ones you haven't written yet
try:
    config = load_config(path)
except Exception:
    config = {}

# Good: handle the one failure you expect, chain anything you translate
try:
    config = load_config(path)
except FileNotFoundError:
    config = DEFAULT_CONFIG
except tomllib.TOMLDecodeError as err:
    msg = f"{path} is not valid TOML: {err}"
    raise ConfigError(msg) from err
```

- `except Exception` is acceptable only at a **top-level boundary** (request handler, worker loop, CLI `main`), and only to log with the traceback and convert to a response or exit code.
- Use `contextlib.suppress(FileNotFoundError)` for an intentional, narrow ignore.
- Don't `return`, `break` or `continue` inside `finally`. It swallows exceptions, and Python 3.14 warns about it (PEP 765).

## A small hierarchy per package (ERR-03)

```python
class BillingError(Exception):
    """Base for all billing errors."""

class PaymentDeclinedError(BillingError):
    def __init__(self, reason: str, *, retryable: bool) -> None:
        super().__init__(f"Payment declined: {reason}")
        self.reason = reason
        self.retryable = retryable          # data the caller needs to decide
```

Callers can then catch `BillingError` broadly or `PaymentDeclinedError` narrowly. Mix in a builtin (`class NotFoundError(BillingError, LookupError)`) when the meaning matches.

## Messages that fix themselves (ERR-04)

A good error message contains **what happened, the offending value, and the way out**:

| Bad | Good |
|---|---|
| `Invalid input` | `Invalid SKU 'ab-12': expected format 'ABC-123'` |
| `File error` | `Config not found at /etc/app.toml: set APP_CONFIG or run 'app init'` |
| `KeyError: 'model'` | `Missing required key 'model' in settings.toml [llm] section` |

This matters more with agents in the loop: the error message is often the only thing the agent sees before its next attempt. A message that names the fix gets fixed in one turn.

Use `err.add_note(...)` (3.11+) to attach context while an exception propagates:

```python
except ValidationError as err:
    err.add_note(f"while importing row {line_no} of {path.name}")
    raise
```

## Exception groups

When several things fail at once (a `TaskGroup`, or a batch validator), use `ExceptionGroup` and handle it with `except*`:

```python
try:
    async with asyncio.TaskGroup() as tg:
        for url in urls:
            tg.create_task(fetch(url))
except* httpx.TimeoutException as group:
    log.warning("%d fetches timed out", len(group.exceptions))
except* httpx.HTTPStatusError as group:
    ...
```

## Logging (ERR-05 … ERR-07)

```python
import logging

log = logging.getLogger(__name__)          # one per module, never the root logger

def save(order: Order) -> None:
    log.info("saving order %s with %d lines", order.id, len(order.lines))   # lazy args
    try:
        repo.save(order)
    except RepositoryError:
        log.exception("failed to save order %s", order.id)   # includes the traceback
        raise
```

- **Libraries** only get loggers. They never configure handlers; that is the application's job.
- **Applications** configure logging once, at startup. In production, emit **structured JSON** (`structlog` or a JSON formatter) with a request or trace ID so logs, traces and agent runs can be joined.
- Levels: `DEBUG` for diagnostics, `INFO` for business events, `WARNING` for recoverable trouble, `ERROR` when an operation failed, `CRITICAL` when the process can't continue.
- **Never log** secrets, tokens, full request bodies, prompts with user data, or personal information (ERR-07). Redact at the formatter so one mistake doesn't leak.

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
```

## assert is for invariants (ERR-08)

```python
assert len(heap) == size, "heap size drifted"   # internal invariant: ok

def withdraw(amount: Decimal) -> None:
    assert amount > 0           # wrong: disappears under `python -O`
    if amount <= 0:             # right
        raise ValueError(f"amount must be positive, got {amount}")
```
