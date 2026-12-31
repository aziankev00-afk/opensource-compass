# Changelog

All notable project changes are documented here.

## [0.2.0] - Unreleased

- Expand test-file discovery across common Python, JavaScript/TypeScript, Go, Java, Ruby, PHP, and C# conventions and test directories.

- Detect community health files stored in the `.github` directory.
- Recognize reStructuredText section headings when checking README run instructions.
- Detect actual test files instead of treating an empty test directory as a test suite.
- Detect YAML workflow files instead of treating an empty workflows directory as CI.
- Recognize common alternate license and pull request template filenames.
- Add a version option to the command-line interface.
- Improve JSON output and create parent directories when writing reports.
- Expand automated tests and add a Python 3.10–3.13 CI matrix.
- Document scoring methodology and known limitations.
- Add issue templates and a pull request template.

## [0.1.0] - Initial prototype

- Add local repository audit and weighted onboarding checklist.
- Add text, Markdown, and JSON report formats.
- Add initial tests and GitHub Actions workflow.
