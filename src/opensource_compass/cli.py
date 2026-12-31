import argparse
import json
from pathlib import Path
from .audit import audit_repository, markdown_report

def main():
    parser = argparse.ArgumentParser(
        prog="opensource-compass",
        description="Check how easy it is for a first-time contributor to get started."
    )
    parser.add_argument("path", nargs="?", default=".", help="Path to a local repository")
    parser.add_argument("--format", choices=("text", "json", "markdown"), default="text")
    parser.add_argument("--output", help="Write the report to a file")
    args = parser.parse_args()

    try:
        report = audit_repository(args.path)
    except ValueError as exc:
        parser.error(str(exc))

    if args.format == "json":
        output = json.dumps(report, indent=2)
    elif args.format == "markdown":
        output = markdown_report(report)
    else:
        output = [
            f"OpenSource Compass — {report['project']}",
            f"First-contributor readiness: {report['score']}/100",
            f"Checks passed: {report['checks_passed']}/{report['checks_total']}",
            "",
        ]
        for item in report["checks"]:
            marker = "✓" if item["passed"] else "!"
            output.append(f"[{marker}] {item['id']}: {item['detail']}")
        output = "\n".join(output)

    if args.output:
        Path(args.output).write_text(output + ("" if output.endswith("\n") else "\n"), encoding="utf-8")
        print(f"Report saved to {args.output}")
    else:
        print(output)

if __name__ == "__main__":
    main()
