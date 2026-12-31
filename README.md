# OpenSource Compass

**A first-contributor experience auditor for open-source repositories.**

OpenSource Compass helps maintainers find friction in the path a newcomer takes from discovering a repository to making a first contribution.

Unlike a general code-quality or security scanner, this early version focuses on contributor onboarding signals: essential community files, setup guidance, run instructions, test instructions, and contribution templates.

## Why this exists

A repository can contain useful software and still be difficult to contribute to. New contributors may not know how to install dependencies, run the project, execute tests, or submit a useful change.

OpenSource Compass turns common onboarding expectations into a transparent checklist with practical next steps.

## Current status

Early prototype (0.1.0). The checks are heuristic and should be treated as guidance, not as a certification or a definitive measure of project quality.

## Features

- Local repository audit; no account or API token required.
- Weighted first-contributor readiness score.
- Checks for README, license, contribution guide, code of conduct, security policy, tests, CI, issue templates, and pull request template.
- README heuristics for setup, run, test, and example instructions.
- Human-readable, Markdown, and JSON reports.
- No runtime dependencies.

## Requirements

- Python 3.10 or newer.

## Install for development

```bash
git clone https://github.com/aziankev00-afk/opensource-compass..git
cd 'opensource-compass.'
python -m venv .venv
```

Activate the environment, then run:

```bash
python -m pip install -e .
```

## Usage

Audit the current repository:

```bash
opensource-compass .
```

Choose a report format:

```bash
opensource-compass . --format markdown --output report.md
opensource-compass . --format json --output report.json
```

You can also run the tool directly from the source tree:

```bash
PYTHONPATH=src python -m opensource_compass.cli .
```

## What the score means

The score is a weighted checklist, not an assessment of code correctness, popularity, security, or project impact. A passing check only means that a detectable signal was found.

The tool does not execute untrusted repository scripts, install project dependencies, or claim that setup instructions actually work. Validating the real newcomer journey is a planned area of development.

## Roadmap

- [ ] Validate Markdown links and anchors.
- [ ] Detect contradictions between setup instructions and project manifests.
- [ ] Add ecosystem-aware setup and test command checks.
- [ ] Add a safe, opt-in contributor journey simulation.
- [ ] Add GitHub repository URL support.
- [ ] Publish reproducible sample reports and scoring methodology.
- [ ] Add localization, starting with Portuguese and Spanish.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
