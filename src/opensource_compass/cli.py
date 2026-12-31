"""Command-line interface for OpenSource Compass."""
import argparse
import json
from pathlib import Path
from . import __version__
from .audit import audit_repository, markdown_report

def main():
    parser = argparse.ArgumentParser(
        prog="opensource-compass",
        description="Check how easy it may be for a first-time contributor to get started.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Path to a local repository (default: current directory)")
    parser.add_argument("--format", choices=("text", "json", "markdown"), default="text", help="Report format")
    parser.add_argument("--output", help="Write the report to a file instead of standard output")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args()
    try:
        report = audit_repository(args.path)
    except ValueError as exc:
        parser.error(str(exc))
    if args.format == "json":
        output = json.dumps(report, indent=2, ensure_ascii=False)
    elif args.format == "markdown":
        output = markdown_report(report)
    else:
        lines = [
            f"OpenSource Compass — {report['project']}",
            f"First-contributor readiness: {report['score']}/100",
            f"Checks passed: {report['checks_passed']}/{report['checks_total']}", "",
        ]
        for item in report["checks"]:
            marker = "✓" if item["passed"] else "!"
            lines.append(f"[{marker}] {item['id']}: {item['detail']}")
        lines.extend(["", report["notice"]])
        output = "\n".join(lines)
    if args.output:
        destination = Path(args.output).expanduser()
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(output.rstrip() + "\n", encoding="utf-8")
        except OSError as exc:
            parser.error(f"Could not write report: {exc}")
        print(f"Report saved to {destination}")
    else:
        print(output)

if __name__ == "__main__":
    main()
