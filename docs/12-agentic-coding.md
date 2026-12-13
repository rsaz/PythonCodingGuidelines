# 12. Agentic coding protocol

**Rules:** AGT-01 … AGT-10

This chapter has two audiences:

- **AI coding agents**: how to work in a Python codebase so that your changes are correct, reviewable and honest.
- **Humans**: how to set up a repo so agents do good work, and how to review what they produce.

## Part A: for agents

### The loop

```text
  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────────┐   ┌──────────┐
  │ 1 Read   │──▶│ 2 Plan   │──▶│ 3 Change │──▶│ 4 Verify     │──▶│ 5 Report │
  │ AGENTS.md│   │ smallest │   │ test     │   │ format       │   │ what     │
  │ pyproject│   │ diff     │   │ first    │   │ lint         │   │ changed, │
  │ code     │   │ that     │   │ then     │   │ type-check   │   │ what ran,│
  │ tests    │   │ solves it│   │ code     │   │ test         │   │ what not │
  └──────────┘   └──────────┘   └──────────┘   └──────┬───────┘   └──────────┘
                                     ▲                │ red
                                     └────────────────┘
```

**1. Read (AGT-01).** Before writing anything:

- `AGENTS.md`, `README.md` and `pyproject.toml`: the Python version, tools, commands and conventions.
- The file you'll change, its tests, and one or two neighbours. Copy their patterns, even where this guide would choose differently.
- For any library call you aren't sure about, **check the installed version** (AGT-03):

```bash
uv pip show httpx                         # which version is installed
uv run python -c "import httpx, inspect; print(inspect.signature(httpx.Client.get))"
```

Your training data lags releases. Signatures change and functions get deprecated.

**2. Plan (AGT-05).** Choose the smallest change that solves the task. List the files you'll touch. If the task needs a new dependency, a schema migration, or a change to a public API, stop and ask (AGT-04).

**3. Change (AGT-10).** For a bug, write the failing test first and run it to see it fail **for the right reason**. Then fix. For a feature, write the tests alongside.

**4. Verify (AGT-02).** Run the gates in this order, and loop until they're clean:

```bash
uv run ruff format .
uv run ruff check --fix .
uv run mypy src tests            # or the project's checker
uv run pytest -x -q
```

**5. Report (AGT-07).** Say plainly:

- what changed, and why
- which commands you ran, with their results
- what you did **not** verify (no integration environment, a flaky test, an assumption)
- any follow-up you noticed but didn't do

### Things you must not do

| Temptation | Why it's wrong | Instead |
|---|---|---|
| Add `# type: ignore` / `# noqa` to get green | Hides the bug from everyone after you (AGT-06) | Fix the type, or scope the suppression and explain it |
| `except Exception: pass` around a failing call | Turns a crash into silent wrong output (ERR-01) | Catch the specific error you can handle |
| Loosen or delete a failing test | Destroys the evidence (TST-07) | Fix the code; if the test is wrong, say so separately |
| `pip install` something to make an import work | An unreviewed dependency (AGT-04, SEC-05) | Ask; prefer the standard library |
| Reformat or rename unrelated code | Buries the real change in noise (AGT-05) | Separate PR, if at all |
| Guess an API from memory | A hallucinated call (AGT-03) | Read the installed source |
| Say "this should work" | Not verification (AGT-02) | Run it and quote the result |
| Mock the function under test | The test proves nothing (TST-06) | Fake the boundary, test the real logic |
| `git push --force`, drop tables, publish | Irreversible (AGT-09) | Ask first |

### Write code the next agent can work with (AGT-08)

Your output becomes the next agent's input. Optimise for **local reasoning**: a reader with one file and a grep should understand it.

- **Explicit types on every boundary.** They're machine-checkable documentation.
- **No magic.** Avoid `__getattr__` tricks, metaclasses, monkeypatching, `globals()` mutation and import-time side effects. An agent (or a person) can't grep for a name that's computed.
- **Greppable names.** `reserve_stock`, not `do_it` or `handle`. Don't build identifiers dynamically (`getattr(self, f"on_{event}")`) when a dict or `match` would do.
- **One concept per module**, a few hundred lines at most. Big files force partial reads.
- **Actionable errors** (ERR-04): the message your code raises is the prompt for the next fix.
- **Tests next to behaviour**: a test file per module, named predictably.

## Part B: for humans

### Make the repo agent-ready

| Do | Effect |
|---|---|
| Ship an `AGENTS.md` with exact commands ([template](../templates/AGENTS.md)) | The agent runs the right checks instead of guessing |
| One `pyproject.toml`, a lockfile and `.python-version` | Reproducible environment and the correct syntax target |
| Fast, offline unit tests | The agent can iterate dozens of times per task |
| Strict types and Ruff `ALL` in CI | Mechanical mistakes get caught automatically |
| Pre-commit hooks | The same gates locally and in CI, whoever commits |
| Protected branches + required checks | No unverified merge, whoever wrote it |
| Harness permissions (allow/deny lists, hooks) | Destructive commands need approval |

### Give good tasks

A good agent task is what you'd give a strong new colleague:

- **Goal and acceptance criteria**: "`reserve()` supports partial reservations; a new test covers stock = 0."
- **Constraints**: "No new dependencies. Don't change the public signature of `InventoryService`."
- **Pointers**: "See `service.py:restock` for the pattern; errors live in `errors.py`."
- **Scope**: one behaviour per task. Big rewrites go in steps, each one green.

### Review AI-written Python

AI-generated code fails in characteristic ways. Look for these on top of your usual review:

| Smell | Where to look |
|---|---|
| **Hallucinated APIs**: methods or arguments that don't exist in your installed version | Calls into third-party libraries; the type checker usually catches them if stubs exist |
| **Phantom dependencies**: new imports or packages, maybe misspelled lookalikes | `pyproject.toml` and `uv.lock` diffs (SEC-05) |
| **Test tampering**: relaxed assertions, new `skip`/`xfail`, deleted cases, `pytest.raises(Exception)` | Test diffs: read them first |
| **Tautological tests**: assert that a mock was called, or recompute the expected value with the same code | Assertions that can't fail |
| **Swallowed errors**: broad `except` with `pass`, `return None` or a default | `except` blocks |
| **Suppression spray**: `# type: ignore`, `# noqa`, `cast()`, `Any` | `rg 'type: ignore\|noqa\|cast\(\|: Any'` on the diff |
| **Over-engineering**: abstract base classes, factories and config for one use case | New classes with a single implementation |
| **Duplicate helpers**: a re-implementation of something already in the codebase or stdlib | New utility functions |
| **Confident comments that are wrong**: docstrings describing behaviour the code doesn't have | Docstrings vs code |
| **Stale idioms**: `typing.List`, `Optional`, `os.path`, `datetime.utcnow()` | Ruff `UP`, `PTH`, `DTZ` catch these |
| **Hidden scope creep**: unrelated edits | Files changed vs the task |

Small diffs are the best defence. Ask for them, and reject PRs you can't review in one sitting.

### Encode the guide where agents will see it

1. Copy [`templates/AGENTS.md`](../templates/AGENTS.md) to your repo root and fill in the project map.
2. For Claude Code, add a `CLAUDE.md` containing `@AGENTS.md` so both conventions point at one file.
3. Point agents at [`rules.toml`](../rules.toml) for rule rationale. It's small, structured and stable, and rule IDs make review comments precise: "violates ERR-02."
4. Enforce what you can in CI. A rule that only lives in prose is a suggestion.
