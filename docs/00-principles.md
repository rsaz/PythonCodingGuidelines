# 0. Principles

> Code is read by people, by tools and now by models. Write for all three.

Most of this guide follows from nine principles. When a rule doesn't cover your case, fall back on these.

## 1. Explicit beats clever, more than ever

The Zen of Python says *explicit is better than implicit*. In 2026 that matters more, because the next person to read your code is often an agent working from a partial view: a grep hit, one file and a stack trace. Metaprogramming, monkeypatching, dynamic attribute access and import-time side effects cost every future reader context. Spend characters on clarity, not on cleverness.

## 2. Types are the contract

A typed signature is documentation that the computer checks. It is the cheapest test suite you will ever write, and the most reliable prompt you can give a model about how to call your code. Type every public boundary and run the checker in strict mode.

## 3. Tools enforce; humans decide

Anything a tool can check (formatting, import order, naming, obvious bugs, types) is the tool's job, not the reviewer's. Code review is for design, naming, correctness and risk. This guide marks every rule with the check that enforces it, and `check = "review"` means a person has to look.

## 4. Fast feedback loops win

A formatter that takes 30 seconds gets skipped. A test suite that takes 10 minutes gets run once. Agents run your checks dozens of times per task, so speed multiplies. That is why this guide standardises on Ruff and uv and asks for a unit suite that runs in seconds.

## 5. Parse at the edges, trust in the core

Untrusted data (HTTP bodies, files, environment variables, **LLM output**) is parsed into typed objects once, at the boundary. Inside, functions accept and return well-typed values and don't re-check them. Errors happen at the edge, loudly.

## 6. Pure core, effects at the edges

Business logic that doesn't touch the network, disk, clock or randomness is trivial to test, safe to refactor and easy to reason about. Inject effects through `Protocol`s.

## 7. Small, local, reversible changes

Small functions, small modules, small diffs. A change you can review in two minutes gets reviewed properly; a 2,000-line diff gets rubber-stamped. This applies twice over to AI-generated changes.

## 8. Verify, don't assume

"It should work" is not evidence. A test that went from red to green is. This applies to humans and agents alike: run the code, run the checks, and say what you ran.

## 9. Local consistency beats global rules

An existing codebase's conventions win over this guide. Change conventions deliberately, in a dedicated change, not one file at a time.

---

## How to read the rules

Each rule has a stable ID (`TYP-05`), a level and an enforcement:

| Level | Meaning |
|---|---|
| **MUST** | A violation blocks the merge. Enforced by CI where a tool exists. |
| **SHOULD** | The default. Deviate only with a written reason (a comment or the PR description). |
| **MAY** | A recommended option, to use when it fits. |

The complete list is in [`rules.toml`](../rules.toml) (machine-readable) and [`rules.md`](rules.md) (generated, human-readable).
