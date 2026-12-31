from pathlib import Path
import re

CHECKS = [
    ("readme", "README.md", 10, "A README explains what the project does and how to start."),
    ("license", "LICENSE", 8, "A license clarifies how others may use and contribute to the code."),
    ("contributing", "CONTRIBUTING.md", 12, "A contribution guide explains the expected workflow."),
    ("code_of_conduct", "CODE_OF_CONDUCT.md", 6, "A code of conduct sets expectations for a welcoming community."),
    ("security", "SECURITY.md", 6, "A security policy explains how to report vulnerabilities responsibly."),
    ("tests", "tests", 10, "A test suite helps contributors check that changes work."),
    ("ci", ".github/workflows", 8, "Continuous integration can catch problems before changes are merged."),
    ("issue_templates", ".github/ISSUE_TEMPLATE", 6, "Issue templates help people report problems clearly."),
    ("pr_template", ".github/pull_request_template.md", 5, "A pull request template tells contributors what information to include."),
]

def _exists(root: Path, relative: str) -> bool:
    return (root / relative).exists()

def _readme_checks(root: Path):
    path = root / "README.md"
    if not path.is_file():
        return [
            ("setup_instructions", False, 8, "Add clear installation or setup instructions."),
            ("run_instructions", False, 8, "Explain how a new contributor can run the project."),
            ("test_instructions", False, 8, "Document the exact command contributors should use to run tests."),
            ("examples", False, 5, "Add a small working example or usage demonstration."),
        ]
    content = path.read_text(encoding="utf-8", errors="replace")
    lower = content.lower()
    setup = any(word in lower for word in ("installation", "install", "getting started", "setup", "quickstart"))
    run = any(word in lower for word in ("usage", "run", "quickstart", "getting started", "example"))
    tests = bool(re.search(r"(pytest|npm test|pnpm test|yarn test|cargo test|go test|make test)", lower))
    examples = "```" in content or "example" in lower or "demo" in lower
    return [
        ("setup_instructions", setup, 8, "Document prerequisites and installation steps."),
        ("run_instructions", run, 8, "Show how to run the project locally."),
        ("test_instructions", tests, 8, "Include the actual test command, such as `pytest` or `npm test`."),
        ("examples", examples, 5, "Add a copy-pasteable example or link to a working demo."),
    ]

def audit_repository(path: str | Path) -> dict:
    root = Path(path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Repository directory does not exist: {root}")

    results = []
    for key, relative, weight, explanation in CHECKS:
        passed = _exists(root, relative)
        results.append({
            "id": key, "passed": passed, "weight": weight,
            "detail": f"Found {relative}" if passed else f"Missing {relative}",
            "recommendation": explanation,
        })

    results.extend({
        "id": key, "passed": passed, "weight": weight,
        "detail": "README contains a likely instruction" if passed else "README instruction not detected",
        "recommendation": recommendation,
    } for key, passed, weight, recommendation in _readme_checks(root))

    total = sum(item["weight"] for item in results)
    earned = sum(item["weight"] for item in results if item["passed"])
    score = round(earned / total * 100) if total else 0
    return {
        "project": root.name,
        "path": str(root),
        "score": score,
        "checks_passed": sum(item["passed"] for item in results),
        "checks_total": len(results),
        "checks": results,
        "notice": "This is an onboarding signal, not a security certification or a judgment of project quality.",
    }

def markdown_report(report: dict) -> str:
    lines = [
        f"# OpenSource Compass report: {report['project']}",
        "",
        f"**First-contributor readiness: {report['score']}/100**",
        f"**Checks passed:** {report['checks_passed']}/{report['checks_total']}",
        "",
        "> " + report["notice"],
        "",
        "## Findings",
        "",
        "| Status | Check | Finding |",
        "|---|---|---|",
    ]
    for item in report["checks"]:
        status = "PASS" if item["passed"] else "ACTION"
        lines.append(f"| {status} | `{item['id']}` | {item['detail']} |")
    lines += ["", "## Recommended next steps", ""]
    missing = [x for x in report["checks"] if not x["passed"]]
    if not missing:
        lines.append("No missing checks were detected by this version.")
    else:
        for index, item in enumerate(missing, 1):
            lines.append(f"{index}. **{item['id']}** — {item['recommendation']}")
    lines += ["", "## Methodology", "", "The score is a transparent weighted checklist of repository files and common README instructions. It does not execute setup commands, validate code correctness, or certify security."]
    return "\n".join(lines) + "\n"
