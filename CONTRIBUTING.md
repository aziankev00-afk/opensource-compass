# Contributing

Thank you for considering a contribution to OpenSource Compass. Contributions of code, documentation, tests, issue reports, and thoughtful feedback are welcome.

## Before you start

1. Read the README and this guide.
2. Search existing issues and pull requests to avoid duplicate work.
3. For substantial changes, open an issue to discuss the proposal first.
4. Keep pull requests focused and explain the problem they solve.

## Development setup

Python 3.10 or newer is required.

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
```

## Run tests

```bash
python -m pytest
```

Please add or update tests when changing behavior. Tests should not depend on network access or execute code from an audited repository.

## Code and documentation expectations

- Prefer clear, small functions and descriptive names.
- Keep the default audit local and non-executing.
- Document heuristic limitations; never present the score as certification.
- Keep output stable and useful for people and automation.
- Do not add dependencies without explaining why they are needed.
- Update CHANGELOG.md for user-visible changes.

## Pull requests

Please include:
- A concise description of the change and the problem it solves.
- The tests or checks you ran.
- Any known limitations or follow-up work.

Be respectful, constructive, and welcoming in discussions.
