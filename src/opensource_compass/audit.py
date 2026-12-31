"""Heuristic checks for the first-contributor experience."""
from fnmatch import fnmatchcase
from pathlib import Path
import os
import re

_CHECKS = (
    ("readme", 10, "Add a README explaining the project."),
    ("license", 8, "Add a license file."),
    ("contributing", 10, "Explain the contribution workflow in CONTRIBUTING.md."),
    ("code_of_conduct", 5, "Set community expectations in CODE_OF_CONDUCT.md."),
    ("security", 5, "Explain private vulnerability reporting in SECURITY.md."),
    ("tests", 10, "Add discoverable test files."),
    ("ci", 8, "Add a YAML workflow under .github/workflows."),
    ("issue_templates", 5, "Add one or more issue templates."),
    ("pr_template", 4, "Add a pull request template."),
)
_PATTERNS = (
    "test*.py", "*_test.py",
    "test*.js", "*.test.js", "*.spec.js", "*.test.jsx", "*.spec.jsx",
    "*.test.ts", "*.spec.ts", "*.test.tsx", "*.spec.tsx",
    "*.test.mjs", "*.spec.mjs", "*.test.cjs", "*.spec.cjs",
    "*_test.go", "*Test.java", "*Tests.java", "*_spec.rb", "*Test.php",
    "*Test.cs", "*Tests.cs",
)
_TEST_DIRECTORIES = ("tests", "test", "__tests__", "spec", "src/test", "src/test/java", "src/test/kotlin")
_IGNORED_DIRECTORIES = {
    ".git", ".venv", "venv", "node_modules", "vendor", "build", "dist",
    "__pycache__", ".tox", ".nox", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", ".next", ".nuxt", "coverage", "target", ".terraform",
}
_README_NAMES = ("README.md", "README.rst", "README.txt")
_CONTRIBUTING_NAMES = ("CONTRIBUTING.md", "CONTRIBUTING.rst", "CONTRIBUTING.txt")
_CODE_OF_CONDUCT_NAMES = ("CODE_OF_CONDUCT.md", "CODE_OF_CONDUCT.rst", "CODE_OF_CONDUCT.txt")
_SECURITY_NAMES = ("SECURITY.md", "SECURITY.rst", "SECURITY.txt")


def _first_existing_file(root, names, directories=(".",)):
    """Return the first matching regular file from conventional locations."""
    return next(
        (root / directory / name
         for directory in directories
         for name in names
         if (root / directory / name).is_file()),
        None,
    )


def _has_rst_heading(content, headings):
    """Return whether content contains a conventional reStructuredText section."""
    lines = content.splitlines()
    for title, underline in zip(lines, lines[1:]):
        normalized_title = title.strip().lower()
        marker = underline.strip()
        if (
            normalized_title in headings
            and len(marker) >= max(3, len(normalized_title))
            and len(set(marker)) == 1
            and marker[0] in ["=", "-", "~", "^", '"', "'", ":", "+", "#", "*"]
        ):
            return True
    return False


def _has_tests(root):
    """Find conventional test filenames without descending into generated or dependency trees."""
    test_directory_parts = tuple(tuple(Path(name).parts) for name in _TEST_DIRECTORIES)
    for current, directories, filenames in os.walk(root, topdown=True, followlinks=False):
        directories[:] = [
            name for name in directories
            if name not in _IGNORED_DIRECTORIES
        ]
        relative_parts = Path(current).relative_to(root).parts
        in_test_directory = any(
            relative_parts[:len(parts)] == parts
            for parts in test_directory_parts
        )
        for filename in filenames:
            if filename.endswith("_test.go"):
                return True
            if (not relative_parts or in_test_directory) and any(
                fnmatchcase(filename, pattern) for pattern in _PATTERNS
            ):
                return True
    return False


def _readme_checks(root):
    path = _first_existing_file(root, _README_NAMES)
    try:
        content = path.read_text(encoding="utf-8", errors="replace") if path else ""
    except OSError:
        content = ""
    lower = content.lower()
    return [
        ("setup_instructions", bool(re.search(r"\b(installation|install|getting started|setup|quickstart|requirements)\b", lower)), 8, "Document setup and installation."),
        ("run_instructions", bool(re.search(r"^#{1,6}\s+.*\b(usage|running|getting started)\b", lower, re.M)) or _has_rst_heading(content, {"usage", "running", "getting started"}) or "run the project" in lower, 7, "Explain how to run the project."),
        ("test_instructions", bool(re.search(r"\b(pytest|python -m unittest|npm test|pnpm test|yarn test|cargo test|go test|make test)\b", lower)), 8, "Document the test command."),
        ("examples", bool(re.search(r"\b(example|demo|demonstration)\b", lower)) or chr(96) * 3 in content, 5, "Include a copy-pasteable example."),
    ]


def audit_repository(path):
    """Inspect local files only; never execute repository code or make network requests."""
    root = Path(path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Repository directory does not exist: {root}")
    workflows = root / ".github" / "workflows"
    issue_dir = root / ".github" / "ISSUE_TEMPLATE"
    detected = {
        "readme": _first_existing_file(root, _README_NAMES) is not None,
        "license": any((root / n).is_file() for n in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")),
        "contributing": _first_existing_file(root, _CONTRIBUTING_NAMES, (".", ".github")) is not None,
        "code_of_conduct": _first_existing_file(root, _CODE_OF_CONDUCT_NAMES, (".", ".github")) is not None,
        "security": _first_existing_file(root, _SECURITY_NAMES, (".", ".github")) is not None,
        "tests": _has_tests(root),
        "ci": workflows.is_dir() and any(p.is_file() and p.suffix.lower() in {".yml", ".yaml"} for p in workflows.iterdir()),
        "issue_templates": (root / ".github" / "ISSUE_TEMPLATE.md").is_file() or (issue_dir.is_dir() and any(p.is_file() for p in issue_dir.iterdir())),
        "pr_template": any((root / n).is_file() for n in (".github/pull_request_template.md", ".github/PULL_REQUEST_TEMPLATE.md", "PULL_REQUEST_TEMPLATE.md")),
    }
    checks = []
    recommendations = {key: rec for key, _, rec in _CHECKS}
    for key, weight, _ in _CHECKS:
        passed = detected[key]
        checks.append({"id": key, "passed": passed, "weight": weight,
                       "detail": "Detected expected file or configuration." if passed else "Expected file or configuration not detected.",
                       "recommendation": recommendations[key]})
    for key, passed, weight, recommendation in _readme_checks(root):
        checks.append({"id": key, "passed": passed, "weight": weight,
                       "detail": "Likely instruction detected in README." if passed else "Instruction not detected in README.",
                       "recommendation": recommendation})
    total = sum(x["weight"] for x in checks)
    earned = sum(x["weight"] for x in checks if x["passed"])
    return {"schema_version": "1.0", "project": root.name, "path": str(root),
            "score": round(earned / total * 100) if total else 0,
            "checks_passed": sum(x["passed"] for x in checks), "checks_total": len(checks),
            "checks": checks,
            "notice": "Heuristic onboarding signals only; not a security certification, code-quality rating, or guarantee that instructions work."}


def markdown_report(report):
    """Render an audit report as Markdown."""
    lines = [f"# OpenSource Compass report: {report['project']}", "",
             f"**First-contributor readiness: {report['score']}/100**",
             f"**Checks passed:** {report['checks_passed']}/{report['checks_total']}", "",
             "> " + report["notice"], "", "## Findings", "",
             "| Status | Check | Weight | Finding |", "|---|---|---:|---|"]
    for item in report["checks"]:
        status = "PASS" if item["passed"] else "ACTION"
        detail = item["detail"].replace("|", "\\|")
        lines.append(f"| {status} | {item['id']} | {item['weight']} | {detail} |")
    lines += ["", "## Recommended next steps", ""]
    missing = [x for x in report["checks"] if not x["passed"]]
    if not missing:
        lines.append("No missing signals were detected by this version.")
    for index, item in enumerate(missing, 1):
        lines.append(f"{index}. **{item['id']}** — {item['recommendation']}")
    lines += ["", "## Limitations", "",
              "Checks detect file names and common README wording, not content quality. "
              "The tool does not execute setup commands, install dependencies, validate links, "
              "inspect code correctness, or certify security.", ""]
    return "\n".join(lines)
