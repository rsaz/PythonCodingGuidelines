# 13. Building AI systems in Python

**Rules:** AIS-01 … AIS-08

Python is the default language for LLM applications, agents, tool servers and eval pipelines. These systems are ordinary distributed software with one unusual component: a **non-deterministic, steerable** dependency. Everything in chapters 1 to 11 applies. This chapter covers what's specific. Examples are provider-neutral; adapt them to your SDK.

## Architecture: a deterministic shell around a probabilistic core

```text
 untrusted input ─▶ [ validate ] ─▶ [ prompt assembly ] ─▶ ( model ) ─▶ [ parse + validate ] ─▶ [ policy gate ] ─▶ tools / side effects
                       Pydantic         templates, versioned       │            Pydantic           allow-list, approval
                                                                    └── timeouts, retries, budget, tracing ──┘
```

Everything in square brackets is ordinary, typed, testable Python. Keep the model's job narrow and the code around it strict.

## Structured output: parse, then trust (AIS-01)

```python
from typing import Literal
from pydantic import BaseModel, Field, ValidationError

class Triage(BaseModel):
    model_config = {"extra": "forbid"}

    category: Literal["bug", "feature", "question"]
    severity: int = Field(ge=1, le=4)
    summary: str = Field(max_length=200)

schema = Triage.model_json_schema()      # hand this to the provider's structured-output option

def parse_triage(raw: str) -> Triage:
    try:
        return Triage.model_validate_json(raw)
    except ValidationError as err:
        err.add_note(f"model output (truncated): {raw[:200]!r}")
        raise
```

- Use the provider's **structured output / JSON schema** mode when it has one, and **still validate**. Schema modes reduce failures; they don't remove the need to check.
- On a validation error, retry **once or twice** and feed back the validation message. Then fail loudly.
- Never `eval` the output, and never index into an unvalidated `dict` (SEC-02).

## Tools are typed functions (AIS-02)

A tool's name, docstring and parameter schema are a prompt. Write them as carefully as public API.

```python
from pydantic import BaseModel, Field

class SearchOrders(BaseModel):
    """Search a customer's orders. Read-only. Returns at most `limit` orders, newest first."""

    customer_id: int = Field(gt=0, description="Internal customer ID, not the email.")
    status: Literal["open", "shipped", "cancelled"] | None = None
    limit: int = Field(default=10, ge=1, le=50)

def search_orders(args: SearchOrders, *, repo: OrderRepository) -> list[OrderSummary]:
    return repo.search(args.customer_id, status=args.status, limit=args.limit)

TOOLS = {"search_orders": (SearchOrders, search_orders)}   # name -> (schema, handler)
```

Good tool design:

- **Narrow and specific** beats generic: `search_orders`, not `run_sql`.
- **Say what it does and doesn't do** in the docstring: read-only, units, limits, which ID it wants.
- **Idempotent** where possible, and accept an idempotency key for writes, because agents retry.
- **Return compact, structured results** with errors as data (`{"error": "customer 42 not found"}`) so the model can recover. Don't return a traceback.
- **Bound the output** (pagination, truncation). A tool that returns 2 MB of JSON blows the context window.

### MCP servers

The **Model Context Protocol** is the standard way to expose tools and data to any agent. The official Python SDK (`mcp`) turns typed functions into MCP tools:

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("inventory")

@mcp.tool()
def check_stock(sku: str) -> int:
    """Return units in stock for a SKU (format 'ABC-123'). Read-only."""
    return service.stock_of(sku)

if __name__ == "__main__":
    mcp.run()
```

The type hints and docstring **become** the tool schema. That's why chapters 3 and 4 matter here.

## Timeouts, retries and budgets (AIS-03)

```python
import asyncio
import random

RETRYABLE: Final = (TimeoutError, RateLimitError, ServiceUnavailableError)

async def call_with_retry[T](
    fn: Callable[[], Awaitable[T]], *, attempts: int = 4, timeout: float = 60.0
) -> T:
    for attempt in range(1, attempts + 1):
        try:
            async with asyncio.timeout(timeout):
                return await fn()
        except RETRYABLE:
            if attempt == attempts:
                raise
            delay = min(2**attempt, 30) * random.uniform(0.5, 1.5)   # noqa: S311  # jitter, not crypto
            await asyncio.sleep(delay)
    raise AssertionError("unreachable")
```

Or use `tenacity`, or the retry built into your provider's SDK. Either way:

- **Retry only transient errors**: timeouts, 429, 5xx. Never retry validation errors or 4xx blindly.
- **Budget the whole run**: max steps, max tokens, max wall-clock time and max cost per task. Stop and report when one runs out.
- **Run independent tool calls concurrently** with `TaskGroup` and a `Semaphore` (chapter 7).

## Side effects behind a gate (AIS-04, AIS-08)

```python
class Risk(StrEnum):
    READ = auto()
    WRITE = auto()
    DESTRUCTIVE = auto()

async def execute(call: ToolCall, *, approver: Approver) -> ToolResult:
    spec = REGISTRY[call.name]                        # unknown tool -> KeyError -> rejected
    if spec.risk is not Risk.READ and not await approver.approve(call):
        return ToolResult.denied(call, reason="not approved")
    audit_log.info("tool=%s risk=%s args=%s", call.name, spec.risk, redact(call.args))
    return await spec.handler(call.args)
```

- **Least privilege**: scoped, short-lived credentials per tool, never the operator's own keys.
- **Human approval** for writes, spending, sending messages and anything irreversible.
- **Run model-written code in a sandbox** (container, microVM or WASM) with no ambient credentials, an egress allow-list, CPU, memory and time limits, and a throwaway filesystem.
- **Assume prompt injection.** Any document, web page or tool result can contain instructions. The gate, not the prompt, is your security boundary.

## Prompts are code (AIS-05)

```text
prompts/
├── triage.v3.md          # system prompt, reviewed like code
└── triage.examples.jsonl # few-shot examples
```

- Keep prompts in **files under version control**, not scattered f-strings, and load them by name and version.
- Separate **instructions** from **data**. Wrap untrusted content in clear delimiters, and escape it.
- **t-strings (3.14)** let a prompt renderer see each interpolated value and escape or wrap it, so user data can't close your delimiters:

```python
def render(template: Template) -> str:
    out: list[str] = []
    for part in template:
        if isinstance(part, str):
            out.append(part)
        else:
            text = str(part.value).replace("</document>", "&lt;/document&gt;")
            out.append(text)
    return "".join(out)

prompt = render(t"Summarise the document.\n<document>\n{user_upload}\n</document>")
```

## Evals are tests (AIS-06)

Changing a model, prompt or tool description changes behaviour, so test it like code:

```python
CASES = load_jsonl("evals/triage.jsonl")      # input + expected labels, curated from real traffic

@pytest.mark.eval                             # deselected by default; runs in CI nightly
@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_triage_category(case: dict[str, str], llm: LLMClient) -> None:
    result = triage(case["input"], llm=llm)
    assert result.category == case["expected_category"]
```

- **Deterministic checks first**: schema validity, required fields, forbidden content, tool-call arguments.
- **Scored evals** (accuracy over a golden set, LLM-as-judge with a rubric) track quality over time. Gate releases on regressions, not on perfection.
- **Record and replay**: cassette real responses (`vcrpy`, `pytest-recording`) so unit tests stay offline and deterministic (TST-05).
- **Turn every production failure into an eval case.**

## Observability (AIS-07)

Agent failures depend on the path taken. Without traces you're guessing.

- Emit **OpenTelemetry** spans per model call and per tool call, using the GenAI semantic conventions: model, token counts, latency, finish reason, tool name.
- Log **inputs and outputs with redaction** (ERR-07), keyed by a run ID.
- Track **cost per task** and **steps per task** as first-class metrics. Rising step counts are an early signal of regression.

## Configuration

```python
class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LLM_")

    model: str                     # pin an explicit model ID in config, never a hard-coded literal
    api_key: SecretStr
    timeout_s: float = 60.0
    max_retries: int = 3
    max_steps: int = 20
    max_cost_usd: Decimal = Decimal("1.00")
```

Model IDs, limits and budgets are **configuration**, reviewed and versioned, so a model upgrade is a one-line, testable change.
