# OpenSource Compass

**A first-contributor experience auditor for open-source repositories.**

OpenSource Compass helps maintainers spot common friction in the path from discovering a repository to making a first contribution.

It checks onboarding signals such as project documentation, contribution guidance, tests, CI workflows, and issue templates. It then produces a transparent checklist and weighted score to help maintainers decide what to improve.

> **Project status:** early alpha (0.2.0). The score is heuristic guidance, not a certification or an objective measure of project quality.

## Why this exists

A repository can contain valuable software and still be difficult to contribute to. New contributors may not know how to install dependencies, run the project, execute tests, or submit a useful change.

OpenSource Compass makes some discoverability gaps visible. It is designed to complement human review, not replace it.

## Features

- Audits a local repository without a GitHub account, API token, or network access.
- Checks common community and contributor files.
- Looks for likely setup, usage, test, and example instructions in the README.
- Detects common test-file conventions for Python, JavaScript/TypeScript, Go, Java, Ruby, PHP, and C#, plus YAML-based CI workflows.
- Produces text, Markdown, and JSON reports.
- Uses a weighted checklist with visible findings and recommendations.
- Does not execute code from the audited repository or install its dependencies.

## Requirements

- Python 3.10 or newer.

## Install

Clone the repository:

```bash
git clone https://github.com/aziankev00-afk/opensource-compass.git
cd opensource-compass
python -m venv .venv
```

Activate the virtual environment, then install the package:

```bash
python -m pip install -e .
```

For development, install the test dependency too:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Audit the current directory:

```bash
opensource-compass .
```

Audit another local repository:

```bash
opensource-compass /path/to/repository
```

Choose a report format:

```bash
opensource-compass . --format markdown --output report.md
opensource-compass . --format json --output report.json
```

Show the installed version:

```bash
opensource-compass --version
```

You can also run from the source tree:

```bash
PYTHONPATH=src python -m opensource_compass.cli .
```

## Checks and scoring

The current version checks for:

| Area | What is detected |
|---|---|
| Project basics | README and license |
| Community guidance | Contribution guide, code of conduct, security policy |
| Development workflow | Test files and YAML CI workflows |
| Collaboration | Issue templates and pull request template |
| README guidance | Likely setup, run, test, and example instructions |

Each check has a weight. The score is the sum of weights for detected signals divided by the sum of all check weights, expressed as a percentage. The report includes each check, its weight, whether it passed, and a suggested next step.

A detected signal does not prove that a document is complete, accurate, current, or useful. Finding a test file does not prove tests pass, and finding setup wording does not prove the instructions work.

See [SCORING.md](docs/SCORING.md) for details.

## Safety and limitations

- The tool only inspects local paths and README text.
- It does not execute repository scripts, install dependencies, or make network requests.
- It does not validate every Markdown link or determine whether setup instructions are correct.
- It does not assess code quality, project popularity, security posture, maintainer responsiveness, or actual newcomer success.
- Its score must not be presented as a security rating or certification.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

GitHub Actions runs the test suite on Python 3.10, 3.11, 3.12, and 3.13 for pushes and pull requests.

## Roadmap

- [ ] Add optional GitHub URL analysis with clearly documented API limits.
- [ ] Validate Markdown links and local anchors.
- [ ] Add ecosystem-aware setup and test-command checks.
- [ ] Publish reproducible sample reports and scoring methodology.
- [ ] Add Portuguese and Spanish localization.
- [ ] Gather maintainer and first-time contributor feedback before changing score weights.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
