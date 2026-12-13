# 8. Testing

**Rules:** TST-01 … TST-09

## Setup

```bash
uv add --dev pytest pytest-cov pytest-randomly hypothesis
uv run pytest                       # whole suite
uv run pytest -x -q --lf            # stop on first failure, rerun last failures
uv run pytest -k reserve            # by keyword
uv run pytest --cov --cov-branch    # with branch coverage
uv run pytest --durations=10        # find slow tests (TST-08)
```

Configuration lives in `pyproject.toml` (see the [template](../templates/pyproject.toml)): `--strict-markers`, `--doctest-modules`, `filterwarnings = ["error"]`, and `xfail_strict = true`.

## Layout and naming (TST-01, TST-02)

```text
src/inventory/service.py   →  tests/test_service.py
src/inventory/models.py    →  tests/test_models.py
```

Name each test as a sentence about behaviour: `test_<unit>_<behaviour>[_when_<condition>]`. When it fails, the name alone should tell you what broke.

## Arrange / Act / Assert

```python
def test_reserve_fails_when_stock_insufficient(service: InventoryService) -> None:
    # Arrange: done by the fixture (3 keyboards in stock)

    # Act / Assert
    with pytest.raises(InsufficientStockError, match=r"only 3 in stock") as exc_info:
        service.reserve("KEY-001", 5)

    assert exc_info.value.available == 3
```

One behaviour per test. Multiple `assert`s are fine when they describe the same outcome.

## Fixtures and fakes (TST-06)

```python
# conftest.py
@pytest.fixture
def repository(keyboard: Product) -> InMemoryProductRepository:
    return InMemoryProductRepository([keyboard])

@pytest.fixture
def service(repository: InMemoryProductRepository) -> InventoryService:
    return InventoryService(repository)
```

Prefer an **in-memory fake that implements the same `Protocol`** over `Mock()`:

| | Mock | Fake |
|---|---|---|
| Survives refactors | No: asserts on call shapes | Yes: asserts on outcomes |
| Catches real bugs | Rarely: it returns what you told it to | Yes: it behaves like the real thing |
| Type-checked | No | Yes |

Mock only at **process boundaries**: HTTP (`respx`, `pytest-httpx`), the clock (`time-machine`), the environment (`monkeypatch.setenv`).

## Tables and properties (TST-04)

```python
@pytest.mark.parametrize(
    ("category", "expected"),
    [
        (Category.HARDWARE, Decimal("0.20")),
        (Category.SERVICE, Decimal("0.10")),
    ],
)
def test_tax_rate_per_category(category: Category, expected: Decimal) -> None:
    assert tax_rate(category) == expected


@given(stock=st.integers(0, 1_000), wanted=st.integers(1, 1_000))
def test_reserve_never_drives_stock_negative(stock: int, wanted: int) -> None:
    ...
```

Property tests (Hypothesis) state an **invariant** and let the library search for counterexamples. They find the edge cases that neither you nor a model thought of: empty inputs, zero, huge values, Unicode. Good invariants include round-trips (`parse(format(x)) == x`), conservation (stock never negative) and idempotence.

## Deterministic, isolated, offline (TST-05)

- **Time:** inject a `Clock`, or freeze it with `time-machine`.
- **Randomness:** inject a `random.Random(seed)`. `pytest-randomly` shuffles test order and reseeds, which exposes hidden coupling between tests.
- **Filesystem:** `tmp_path`. Never write into the repo.
- **Network:** blocked. Use `pytest-socket` to make an accidental call fail loudly.
- **Environment:** `monkeypatch.setenv` / `delenv`, never a real `.env`.

## Coverage (TST-09)

Gate on **branch** coverage with a floor (`fail_under = 90`) and let it ratchet up. Coverage shows what was **executed**, not what was **checked**. For critical modules, run mutation testing (`mutmut`) now and then to find tests that execute code without asserting anything.

## Snapshot and golden tests

For large structured outputs (rendered reports, API payloads, LLM prompt assembly), use snapshot testing (`inline-snapshot`, `syrupy`). Review snapshot diffs as carefully as code diffs.

## The integrity rules (TST-03, TST-07)

These matter most when an agent writes the change:

1. **Bug fix → failing test first.** Write the test, see it fail for the right reason, then fix.
2. **Never weaken a test to pass.** That includes loosening an assertion, adding `skip`/`xfail`, deleting the test, or catching the exception inside the test.
3. **If the test is wrong**, fix it in its own commit with a message that explains why the old expectation was incorrect.
4. **Don't test the mock.** `mock.assert_called_once_with(...)` as the only assertion proves nothing about behaviour.

## Test pyramid for services

| Level | What | Speed | Share |
|---|---|---|---|
| Unit | pure functions, services with fakes | milliseconds | most |
| Integration | real database in a container (`testcontainers`), real HTTP to a local stub | seconds | some |
| End-to-end | the deployed thing, smoke paths only | minutes | few |

Mark the slow levels (`@pytest.mark.integration`) and run them in CI, not on every save.
