# 4. Docstrings & comments

**Rules:** DOC-01 … DOC-05

## Google style, without types (DOC-01, DOC-02)

```python
def reserve(self, sku: str, quantity: int, *, allow_partial: bool = False) -> Reservation:
    """Hold ``quantity`` units of ``sku`` and decrement stock.

    Args:
        sku: Product to reserve.
        quantity: Units wanted; must be positive.
        allow_partial: If true, reserve whatever is in stock instead of
            failing when stock is short.

    Returns:
        The reservation that was made.

    Raises:
        ValueError: If ``quantity`` is not positive.
        UnknownProductError: If ``sku`` does not exist.
        InsufficientStockError: If stock is short and ``allow_partial`` is false.

    Example:
        >>> service.reserve("KEY-001", 2).quantity
        2
    """
```

The rules:

- **Summary line**: one line, imperative mood ("Return…", not "Returns…"), ending with a period.
- **No types in the docstring.** Write `sku: Product to reserve.`, not `sku (str): …`. The annotation is the source of truth, and duplicates drift.
- **Document behaviour the signature can't express**: units, ranges, side effects, what `None` means, ordering, thread safety, complexity when it matters.
- **Raises**: list every exception a caller is expected to handle (DOC-03).
- **Example**: a doctest when it's short and deterministic (DOC-05). It runs under `pytest --doctest-modules`, so it stays true.

`ruff` with `[tool.ruff.lint.pydocstyle] convention = "google"` enforces the structure.

### Before and after

The original version of this guide used this example:

```python
def add_binary(a: int, b: int)-> int:
    """
    Returns the sum of two decimal numbers in binary format.

    Parameters:
        a (int): First number to add
        b (int): Second number to add

    Returns:
        binary (int): Binary int of the sum of a and b
    """
    binary_sum = bin(a+b)[2:]
    return int(binary_sum)
```

What's wrong with it: the summary isn't on the first line, the mood is wrong, the section is `Parameters` (NumPy style) and not `Args`, types are duplicated, and it doesn't say what the odd return value means. Most important, returning an `int` whose decimal digits spell a binary number is a trap. Return a `str`:

```python
def add_binary(a: int, b: int) -> str:
    """Return the sum of two integers as a binary string.

    Args:
        a: First addend.
        b: Second addend.

    Returns:
        The sum in base 2, without the ``0b`` prefix.

    Example:
        >>> add_binary(2, 3)
        '101'
    """
    return format(a + b, "b")
```

## Module and class docstrings

```python
"""Billing: invoices, payments and refunds.

Everything in this package works in integer minor units (cents). Convert at
the API boundary with ``money.from_decimal``.
"""
```

A class docstring describes what an instance **is** and lists its public `Attributes:`. `__init__` documents its `Args:`.

## Comments: why, not what (DOC-04)

```python
# Bad: says what the code already says
i += 1  # increment i

# Good: a constraint the code can't express
# Stripe retries webhooks for 3 days; keep idempotency keys at least that long.
IDEMPOTENCY_TTL: Final = timedelta(days=4)

# Good: a pointer to the decision
# Linear scan on purpose: n < 20 and a dict would cost more to build. See #311.
```

## Docs that agents use

Agents rely on docstrings more than humans do: they often see a function's signature and docstring without its callers. So:

- Put the **contract** in the docstring (preconditions, units, errors), not in a wiki.
- Make error messages actionable (ERR-04). They are documentation the agent sees at the moment it needs it.
- Keep `AGENTS.md` and `README.md` commands **runnable**. A stale command costs every agent a failed attempt.
- Consider an [`llms.txt`](https://llmstxt.org) at the root of your docs site: a curated Markdown index that agents can fetch.
