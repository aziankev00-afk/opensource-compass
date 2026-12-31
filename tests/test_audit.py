from opensource_compass.audit import audit_repository, markdown_report

def test_empty_repo_has_zero_score(tmp_path):
    report = audit_repository(tmp_path)
    assert report["score"] == 0
    assert report["checks_passed"] == 0

def test_complete_basic_repo_scores_all_checks(tmp_path):
    paths = [
        "README.md", "LICENSE", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md",
        "SECURITY.md", "tests", ".github/workflows", ".github/ISSUE_TEMPLATE",
        ".github/pull_request_template.md",
    ]
    for relative in paths:
        target = tmp_path / relative
        if relative.endswith(".md") or relative == "LICENSE":
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("Installation\nUsage\nRun tests with pytest\nExample: hello", encoding="utf-8")
        else:
            target.mkdir(parents=True, exist_ok=True)
    report = audit_repository(tmp_path)
    assert report["score"] == 100
    assert report["checks_passed"] == report["checks_total"]

def test_markdown_report_contains_score(tmp_path):
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    report = audit_repository(tmp_path)
    rendered = markdown_report(report)
    assert "First-contributor readiness:" in rendered
    assert "Recommended next steps" in rendered
