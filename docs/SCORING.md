# Scoring methodology

OpenSource Compass uses a weighted checklist to surface repository onboarding signals. The score is intended to help maintainers prioritize a human review.

## Current checks

| Check | Weight |
|---|---:|
| README | 10 |
| License | 8 |
| Contributing guide | 10 |
| Code of conduct | 5 |
| Security policy | 5 |
| Discoverable test file | 10 |
| YAML CI workflow | 8 |
| Issue template | 5 |
| Pull request template | 4 |
| README setup instructions | 8 |
| README run instructions | 7 |
| README test instructions | 8 |
| README example | 5 |
| **Total** | **93** |

The score is calculated as the rounded percentage of passed check weights divided by all check weights.

## Interpretation

A passing check means only that the tool detected a file or text pattern. It does not mean the content is complete, accurate, maintained, or effective. A missing check is a prompt for review, not necessarily a defect: projects may intentionally use different conventions or host documentation elsewhere.

## Known limitations

- README checks are keyword-based and may produce false positives or false negatives.
- Test detection looks for common file names and locations; it does not understand every language or test framework.
- CI detection checks for YAML files in `.github/workflows`; it does not validate workflow syntax or success.
- Community files are detected by common file names; equivalent documentation may exist elsewhere.
- No code is executed and no external service is queried.

The score is not a security assessment, code-quality grade, popularity metric, or prediction of project success. Do not use it as the sole basis for comparing projects.


## Test-file discovery

The tests check looks for common test-file naming conventions in conventional test directories
such as `tests/`, `test/`, `__tests__/`, `spec/`, and Java-style `src/test/` locations.
It recognizes common filename patterns for Python, JavaScript/TypeScript, Go, Java, Ruby,
PHP, and C#. This is a filename-based heuristic: it does not prove that a test is valid,
discoverable by a test runner, or passing.
