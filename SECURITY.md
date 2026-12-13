# Security policy

This repository is mostly documentation. It also ships code that people copy into their own projects: the files in `templates/` (CI workflows, pre-commit and tool configuration), `scripts/build.py` and the example package. A flaw there could spread, so we take reports seriously.

## What to report

- A template that weakens a project's security, such as a CI workflow with excessive permissions, an unpinned or compromised action or hook, or a configuration that disables a security check
- Guidance in the docs that would lead readers to write insecure code
- A vulnerability in `scripts/build.py` or the site, such as script injection in `site/index.html`

## How to report

**Do not open a public issue.** Use GitHub's private vulnerability reporting:

1. Go to the [Security tab](https://github.com/rsaz/PythonCodingGuidelines/security).
2. Click **Report a vulnerability**.
3. Describe the problem, where it is, and how it could be exploited.

You'll get an acknowledgement within 7 days. Once a fix is merged, we'll credit you in the release notes unless you'd rather stay anonymous.

## Supported versions

Only the latest commit on `main` is supported. The templates follow the guide as it stands today.
