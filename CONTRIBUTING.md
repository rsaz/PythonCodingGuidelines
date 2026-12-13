# Contributing

Thanks for helping make Python guidelines that people and AI agents can both rely on. Every kind of contribution is welcome: a typo fix, a better example, a challenge to a rule, a new rule, or a translation.

## Ways to contribute

| You want to… | Do this |
|---|---|
| Ask a question or float an idea | Start a [discussion](https://github.com/rsaz/PythonCodingGuidelines/discussions) |
| Challenge or change an existing rule | Open a **Rule change** issue |
| Propose a new rule | Open a **New rule** issue |
| Report a mistake (wrong fact, broken example or link) | Open a **Bug** issue |
| Fix something small | Open a pull request directly |
| Report a security problem in the templates or scripts | See [SECURITY.md](SECURITY.md). Don't open a public issue. |

**Disagreeing is contributing.** The guide asks readers to try to disprove its rules. If you can back a better practice with a measurement, a PEP, documentation or a real-world example, open an issue.

## How rules work

[`rules.toml`](rules.toml) is the single source of truth. Each rule has:

```toml
[[rule]]
id = "ERR-02"                  # area prefix + number; permanent, never reused
level = "MUST"                 # MUST | SHOULD | MAY (RFC 2119)
title = "Chain exceptions: raise NewError(...) from err"
why = "Keeps the root cause in the traceback..."
check = "ruff B904"            # tool + rule code, or "review"
```

A good rule is:

- **Specific**: a reader can tell whether code follows it.
- **Justified**: the `why` names a concrete failure the rule prevents.
- **Enforceable**: `check` names a tool and rule code where one exists. `review` is fine when no tool can check it.
- **Current**: it reflects the Python and tooling of today, with links to PEPs or docs.
- **Agent-friendly**: an AI agent could follow it without asking a clarifying question.

**Levels.** Use MUST only when a violation should block a merge. Most rules are SHOULD.

**IDs are permanent.** New rules go at the end of their area (`TYP-11`). To retire a rule, keep its ID, start its `why` with `Deprecated:` and say what replaces it.

## Making a change

```bash
git clone https://github.com/rsaz/PythonCodingGuidelines
cd PythonCodingGuidelines
git switch -c my-change

# 1. Edit rules.toml and/or the matching chapter in docs/
# 2. Regenerate derived files (docs/rules.md and the site data)
uv run scripts/build.py

# 3. If you touched the example package, run its gates
cd examples/inventory
uv sync
uv run ruff format . && uv run ruff check . && uv run mypy src tests && uv run pytest --cov
```

Preview the site by opening `site/index.html` in a browser. It is one static file with no build step.

### Checklist before opening a PR

- [ ] `uv run scripts/build.py --check` passes (generated files are current and every cited rule ID exists)
- [ ] Code in docs follows the rules it sits next to
- [ ] Claims about Python versions, PEPs and tools link to a source
- [ ] The example package still passes format, lint, type-check and tests (if touched)
- [ ] One topic per PR

CI runs all of this on every pull request.

## Writing style

- Plain, direct English. Short sentences. Sentence-case headings.
- Lead with the rule, then the reason, then the example.
- Show **bad → good** code side by side when the difference isn't obvious.
- Don't state a version feature you haven't checked against the "What's New" page.

## AI-assisted contributions

Contributions written with AI tools are welcome. The rules in this guide apply to them: you are responsible for every line, so **read and verify everything**, run the checks, and describe what you verified in the PR. [`AGENTS.md`](AGENTS.md) tells coding agents how to work in this repository.

## Review and merge

A maintainer reviews each PR, usually within a week. Rule changes may stay open longer for discussion. PRs are squash-merged, so the PR title becomes the commit message. Write it as a short imperative sentence ("Add TYP-11 for TypedDict closed=True").

## Code of conduct

Everyone taking part agrees to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
