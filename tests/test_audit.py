from opensource_compass.audit import audit_repository, markdown_report


def make_file(root, relative, content="placeholder"):
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


def test_missing_directory_raises_value_error(tmp_path):
    try:
        audit_repository(tmp_path / "missing")
    except ValueError as exc:
        assert "does not exist" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_empty_repository_has_zero_score(tmp_path):
    report = audit_repository(tmp_path)
    assert report["score"] == 0
    assert report["checks_passed"] == 0
    assert report["checks_total"] == 13
    assert report["schema_version"] == "1.0"


def test_complete_repository_passes_all_checks(tmp_path):
    make_file(tmp_path, "README.md", """# Demo

## Installation
Install the project.

## Usage
Run the project locally.

## Tests
Run tests with pytest.

## Example
A simple demonstration.
""")
    for name in ("LICENSE", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md"):
        make_file(tmp_path, name)
    make_file(tmp_path, "tests/test_demo.py", "def test_demo():\n    assert True\n")
    make_file(tmp_path, ".github/workflows/ci.yml", "name: CI\n")
    make_file(tmp_path, ".github/ISSUE_TEMPLATE/bug.md", "# Bug report\n")
    make_file(tmp_path, ".github/pull_request_template.md", "# Summary\n")
    report = audit_repository(tmp_path)
    assert report["score"] == 100
    assert report["checks_passed"] == report["checks_total"] == 13


def test_tests_directory_without_test_file_does_not_pass(tmp_path):
    (tmp_path / "tests").mkdir()
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is False


def test_ci_directory_without_workflow_does_not_pass(tmp_path):
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "ci")
    assert check["passed"] is False


def test_yaml_workflow_is_detected(tmp_path):
    make_file(tmp_path, ".github/workflows/checks.yaml", "name: checks\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "ci")
    assert check["passed"] is True


def test_license_alternate_names_are_detected(tmp_path):
    make_file(tmp_path, "LICENSE.md", "MIT")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "license")
    assert check["passed"] is True


def test_root_pull_request_template_is_detected(tmp_path):
    make_file(tmp_path, "PULL_REQUEST_TEMPLATE.md", "# Summary")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "pr_template")
    assert check["passed"] is True


def test_markdown_report_lists_findings_and_limitations(tmp_path):
    make_file(tmp_path, "README.md", "# Demo")
    rendered = markdown_report(audit_repository(tmp_path))
    assert "First-contributor readiness:" in rendered
    assert "Recommended next steps" in rendered
    assert "does not execute setup commands" in rendered


def test_report_score_is_bounded(tmp_path):
    report = audit_repository(tmp_path)
    assert 0 <= report["score"] <= 100


def test_restructuredtext_readme_and_community_files_are_detected(tmp_path):
    make_file(tmp_path, "README.rst", """Demo
====

Installation
------------

## Usage
Run the project locally.

Run tests with pytest.

Example
-------
A small demonstration.
""")
    for name in ("LICENSE", "CONTRIBUTING.rst", "CODE_OF_CONDUCT.rst", "SECURITY.rst"):
        make_file(tmp_path, name)
    report = audit_repository(tmp_path)
    checks = {item["id"]: item["passed"] for item in report["checks"]}
    assert checks["readme"] is True
    assert checks["setup_instructions"] is True
    assert checks["test_instructions"] is True
    assert checks["examples"] is True
    assert checks["contributing"] is True
    assert checks["code_of_conduct"] is True
    assert checks["security"] is True


def test_markdown_readme_takes_precedence_over_restructuredtext(tmp_path):
    make_file(tmp_path, "README.md", "# Demo\n\n## Usage\nRun the project.")
    make_file(tmp_path, "README.rst", "Other README")
    report = audit_repository(tmp_path)
    checks = {item["id"]: item["passed"] for item in report["checks"]}
    assert checks["run_instructions"] is True


def test_restructuredtext_usage_section_is_detected(tmp_path):
    make_file(tmp_path, "README.rst", """Demo
====

Usage
-----

Execute the command from your terminal.
""")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "run_instructions")
    assert check["passed"] is True


def test_github_directory_community_files_are_detected(tmp_path):
    for name in (
        ".github/CONTRIBUTING.md",
        ".github/CODE_OF_CONDUCT.md",
        ".github/SECURITY.md",
    ):
        make_file(tmp_path, name)
    report = audit_repository(tmp_path)
    checks = {item["id"]: item["passed"] for item in report["checks"]}
    assert checks["contributing"] is True
    assert checks["code_of_conduct"] is True
    assert checks["security"] is True


def test_root_community_files_take_precedence_over_github_directory(tmp_path):
    make_file(tmp_path, "CONTRIBUTING.md", "root")
    make_file(tmp_path, ".github/CONTRIBUTING.md", "github")
    from opensource_compass.audit import _first_existing_file, _CONTRIBUTING_NAMES

    assert _first_existing_file(tmp_path, _CONTRIBUTING_NAMES, (".", ".github")) == tmp_path / "CONTRIBUTING.md"


def test_python_test_filename_without_underscore_is_detected(tmp_path):
    make_file(tmp_path, "testapp.py", "def test_app():\n    assert True\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True


def test_go_test_file_is_detected(tmp_path):
    make_file(tmp_path, "main_test.go", "package main\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True


def test_java_test_file_in_conventional_directory_is_detected(tmp_path):
    make_file(tmp_path, "src/test/java/AppTest.java", "class AppTest {}\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True


def test_ruby_spec_file_is_detected(tmp_path):
    make_file(tmp_path, "spec/app_spec.rb", "describe App do; end\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True


def test_csharp_test_file_is_detected(tmp_path):
    make_file(tmp_path, "tests/AppTests.cs", "class AppTests {}\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True


def test_nested_go_package_test_file_is_detected(tmp_path):
    make_file(tmp_path, "internal/handler/handler_test.go", "package handler\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True


def test_php_test_file_is_detected(tmp_path):
    make_file(tmp_path, "tests/ExampleTest.php", "<?php\n")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True


def test_dependency_and_generated_directories_are_ignored_for_test_discovery(tmp_path):
    make_file(tmp_path, "tests/node_modules/example/example.test.js")
    make_file(tmp_path, "tests/dist/generated.test.js")
    make_file(tmp_path, "src/.pytest_cache/test_fake.py")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is False


def test_test_files_inside_normal_nested_test_directory_are_detected(tmp_path):
    make_file(tmp_path, "tests/unit/components/button.test.tsx")
    report = audit_repository(tmp_path)
    check = next(item for item in report["checks"] if item["id"] == "tests")
    assert check["passed"] is True
