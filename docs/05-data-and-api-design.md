# 5. Data modelling & API design

**Rules:** DAT-01 … DAT-08

## Choosing a data container

| You need | Use | Why |
|---|---|---|
| Internal value object | `@dataclass(frozen=True, slots=True, kw_only=True)` | Immutable, hashable, lean, explicit at the call site |
| Data from outside (HTTP, files, env, **LLM output**) | **Pydantic** `BaseModel` (or `msgspec.Struct` for raw speed) | Parsing, validation, coercion, JSON Schema |
| Typing an existing dict (kwargs, JSON you don't own) | `TypedDict` | Zero runtime cost, keeps the dict |
| Fixed set of named values | `StrEnum` / `IntEnum` / `Enum` | Exhaustive `match`, typo-proof |
| Tiny immutable record, tuple semantics needed | `NamedTuple` | Unpacking, indexing |
| Settings from the environment | `pydantic-settings` `BaseSettings` | Typed config, `SecretStr` |

Avoid plain `dict[str, Any]` as a domain object: it's invisible to the type checker and to the next reader.

## Dataclasses done right (DAT-01, DAT-03)

```python
from dataclasses import dataclass, field, replace

@dataclass(frozen=True, slots=True, kw_only=True)
class Order:
    id: OrderId
    lines: tuple[OrderLine, ...] = ()                # immutable collection
    tags: frozenset[str] = frozenset()
    metadata: dict[str, str] = field(default_factory=dict)   # never `= {}`

    def __post_init__(self) -> None:
        if not self.lines:
            msg = f"Order {self.id} has no lines: add at least one OrderLine"
            raise ValueError(msg)

    @property
    def total(self) -> Decimal:
        return sum((line.subtotal for line in self.lines), start=Decimal(0))

paid = replace(order, status=Status.PAID)            # "mutate" by copying
```

- `frozen=True`: no accidental mutation, so instances are safe to share and hash.
- `slots=True`: less memory, faster attribute access, and typos in attribute names raise an error.
- `kw_only=True`: `Order(id=..., lines=...)` stays correct when fields are reordered.

## Parse, don't validate (DAT-02)

```python
from pydantic import BaseModel, Field, ConfigDict

class CreateOrder(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

    customer_id: int = Field(gt=0)
    sku: str = Field(pattern=r"^[A-Z]{3}-\d{3}$")
    quantity: int = Field(ge=1, le=1_000)

def handle(raw: bytes) -> Order:
    request = CreateOrder.model_validate_json(raw)  # raises ValidationError with paths
    return place_order(request)                     # from here on, data is trusted
```

`extra="forbid"` rejects unknown keys instead of silently ignoring a typo such as `quantiy`.

## Closed sets (DAT-04)

```python
from enum import StrEnum, auto

class Status(StrEnum):
    PENDING = auto()      # "pending"
    PAID = auto()
    SHIPPED = auto()

def next_step(status: Status) -> str:
    match status:
        case Status.PENDING: return "charge card"
        case Status.PAID: return "ship"
        case Status.SHIPPED: return "done"
        case _: assert_never(status)
```

## Pure core, effects at the edges (DAT-05)

```python
# Hard to test: reaches out to the world from inside the logic
def is_overdue(invoice_id: int) -> bool:
    invoice = db.fetch(invoice_id)
    return invoice.due < datetime.now()

# Easy to test: the logic is pure; effects are passed in
def is_overdue(invoice: Invoice, *, now: datetime) -> bool:
    return invoice.due < now
```

Structure services as **functional core, imperative shell**: a thin shell does I/O and calls pure functions that hold the decisions. The [example package](../examples/inventory) shows this with a `Protocol` repository.

## Public API (DAT-06)

```python
# my_package/__init__.py
from my_package.client import Client
from my_package.errors import MyPackageError, NotFoundError

__all__ = ["Client", "MyPackageError", "NotFoundError"]
```

Anything not re-exported, or prefixed with `_`, is internal and can change without notice. This tells agents what they may rely on.

## Time and money (DAT-07, DAT-08)

```python
from datetime import UTC, datetime
from decimal import Decimal, ROUND_HALF_EVEN
from zoneinfo import ZoneInfo

created_at = datetime.now(UTC)                          # aware, UTC internally
local = created_at.astimezone(ZoneInfo("Europe/Lisbon"))  # convert only for display

price = Decimal("19.99")                                # from a str, never from a float
tax = (price * Decimal("0.23")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
```

## Identifiers

Python 3.14 adds `uuid.uuid7()`: time-ordered UUIDs that index well in databases. Prefer it over `uuid4()` for new primary keys.
