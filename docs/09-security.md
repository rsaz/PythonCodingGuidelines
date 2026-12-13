# 9. Security & supply chain

**Rules:** SEC-01 … SEC-07

## The short list

| Never | Instead | Ruff |
|---|---|---|
| Hard-coded secrets | Environment or secret manager, via `pydantic-settings` + `SecretStr` | `S105`, `S106` |
| `eval`, `exec` on input | A parser: `json.loads`, `ast.literal_eval`, a Pydantic model | `S307`, `S102` |
| `pickle.load` / `yaml.load` on untrusted bytes | JSON / `yaml.safe_load` / msgspec | `S301`, `S506` |
| `subprocess.run(f"git log {ref}", shell=True)` | `subprocess.run(["git", "log", ref], check=True)` | `S602`, `S604` |
| `f"SELECT * FROM users WHERE id = {uid}"` | `cursor.execute("... WHERE id = ?", (uid,))` | `S608` |
| `random` for tokens | `secrets.token_urlsafe(32)` | `S311` |
| `hashlib.md5` for passwords | `argon2-cffi` / `hashlib.scrypt` | `S324` |
| `requests.get(url)` with no timeout | an explicit timeout on every call | `S113` |
| `tarfile.extractall(path)` | `extractall(path, filter="data")` (the default from 3.14) | `S202` |

## Secrets (SEC-01)

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env")

    database_url: SecretStr
    api_key: SecretStr
    debug: bool = False

settings = Settings()                       # fails fast if something is missing
connect(settings.database_url.get_secret_value())
print(settings.api_key)                     # SecretStr('**********')
```

- `.env` is listed in `.gitignore`; commit `.env.example` with dummy values.
- Pre-commit's `detect-private-key` and a scanner such as `gitleaks` catch accidents.
- **Agent transcripts are logs.** Don't paste secrets into prompts, and don't let tools echo them.

## Untrusted input includes model output (SEC-02)

An LLM's output can be steered by anything in its context: a web page, an email or a document can carry instructions (prompt injection). Treat model output exactly like an HTTP request body:

```python
# Never
result = eval(llm_response)
subprocess.run(llm_response, shell=True)

# Always: parse into a schema, then act through a narrow, allow-listed API
action = Action.model_validate_json(llm_response)
match action:
    case SearchAction(query=q): return search(q)
    case _: raise UnsupportedActionError(action)
```

## Template strings for safe interpolation (3.14, PEP 750)

t-strings look like f-strings but produce a `Template` object, so a library can escape each interpolated value **before** combining:

```python
from string.templatelib import Template

def sql(template: Template) -> tuple[str, list[object]]:
    """Turn a t-string into a parameterised query."""
    parts, params = [], []
    for item in template:
        if isinstance(item, str):
            parts.append(item)
        else:
            parts.append("?")
            params.append(item.value)
    return "".join(parts), params

query, params = sql(t"SELECT * FROM users WHERE name = {name} AND age > {age}")
# ("SELECT * FROM users WHERE name = ? AND age > ?", [name, age])
```

The same idea works for HTML escaping, shell arguments and prompt templates (see [chapter 13](13-building-ai-systems.md)).

## Supply chain (SEC-05, SEC-06)

Models sometimes recommend packages that don't exist, and attackers register those names ("slopsquatting"). Before adding a dependency:

1. **Does it exist and is it the right one?** Check pypi.org/project/NAME, and that the linked source repository matches.
2. **Is it alive?** Recent releases, more than one maintainer, real download numbers.
3. **Do you need it?** The standard library has `tomllib`, `zoneinfo`, `graphlib`, `sqlite3`, `concurrent.futures`, `pathlib` and, since 3.14, `compression.zstd`.
4. **Pin and lock it.** `uv add` writes a version range; `uv.lock` pins exact versions with hashes.

In CI:

```bash
uv lock --check                                   # lock matches pyproject
uv export --frozen --format requirements-txt > req.txt && uvx pip-audit -r req.txt
```

When publishing, use **Trusted Publishing** (OIDC from CI, no API tokens) and attestations. `uv publish` and `pypa/gh-action-pypi-publish` both support them.

## Agents and permissions

When you run coding agents on a repository:

- Give them the **least privilege** that works: no production credentials in the dev environment, read-only tokens where possible.
- Require approval for network, publishing and destructive commands. Most agent harnesses support allow and deny lists or hooks.
- Review lockfile diffs in PRs from agents. An unexpected new dependency is a red flag.
