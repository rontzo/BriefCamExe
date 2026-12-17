"""Quality gate: decide whether a test run is good enough, from pytest's JUnit XML report.

Usage:  python infra/ci/quality_gate.py <junit.xml>

Thresholds come from environment variables, so the CI pipeline (or a person) sets them without a code change:
    GATE_MIN_PASS_RATE   minimum % of executed tests (skipped ones excluded) that must pass   default 100
    GATE_MAX_FAILURES    maximum failed + errored tests; -1 = no limit                         default 0
    GATE_MAX_SKIPPED     maximum skipped tests; -1 = no limit                                  default -1
    GATE_MIN_TESTS       minimum executed tests, so an empty or broken run cannot pass         default 1

Exit codes:  0 = gate passed,  1 = gate failed,  2 = results missing or unreadable, or a threshold is invalid.
When GITHUB_STEP_SUMMARY is set (GitHub Actions), a Markdown summary is appended to it.
"""
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

EXIT_PASSED, EXIT_FAILED, EXIT_NO_RESULTS = 0, 1, 2


def _env_number(name, default, cast):
    raw = os.environ.get(name, "").strip()
    try:
        return cast(raw) if raw else default
    except ValueError:
        raise SystemExit(_error(f"{name}={raw!r} is not a number", EXIT_NO_RESULTS))


def _error(message, code):
    print(f"::error title=Quality gate::{message}")
    return code


def read_counts(junit_path: Path) -> dict:
    """Totals over every <testsuite> in the file (pytest writes one, other tools may write several)."""
    root = ET.parse(junit_path).getroot()
    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
    counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    for suite in suites:
        for key in counts:
            counts[key] += int(suite.get(key, 0))
    counts["failed"] = counts["failures"] + counts["errors"]
    counts["executed"] = counts["tests"] - counts["skipped"]
    counts["passed"] = counts["executed"] - counts["failed"]
    return counts


def failed_tests(junit_path: Path, limit=20):
    """Names of the failed / errored tests, for the summary."""
    names = []
    for case in ET.parse(junit_path).getroot().iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            names.append(f"{case.get('classname', '')}::{case.get('name', '')}")
    return names[:limit]


def evaluate(counts, min_pass_rate, max_failures, max_skipped, min_tests):
    """Returns (pass_rate, list of (check, threshold, actual, ok))."""
    executed = counts["executed"]
    pass_rate = 100.0 * counts["passed"] / executed if executed else 0.0
    checks = [
        ("Executed tests", f">= {min_tests}", executed, executed >= min_tests),
        ("Pass rate", f">= {min_pass_rate:g}%", f"{pass_rate:.1f}%", pass_rate >= min_pass_rate),
    ]
    if max_failures >= 0:
        checks.append(("Failed + errored", f"<= {max_failures}", counts["failed"], counts["failed"] <= max_failures))
    if max_skipped >= 0:
        checks.append(("Skipped", f"<= {max_skipped}", counts["skipped"], counts["skipped"] <= max_skipped))
    return pass_rate, checks


def write_summary(text):
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write(text + "\n")


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return EXIT_NO_RESULTS
    junit_path = Path(argv[1])
    if not junit_path.is_file():
        write_summary("## Quality gate: NO RESULTS\n\nThe test run produced no JUnit report.")
        return _error(f"No test results at {junit_path}: the tests did not run or crashed before reporting", EXIT_NO_RESULTS)
    try:
        counts = read_counts(junit_path)
    except (ET.ParseError, ValueError) as error:
        return _error(f"Cannot read {junit_path}: {error}", EXIT_NO_RESULTS)

    pass_rate, checks = evaluate(
        counts,
        min_pass_rate=_env_number("GATE_MIN_PASS_RATE", 100.0, float),
        max_failures=_env_number("GATE_MAX_FAILURES", 0, int),
        max_skipped=_env_number("GATE_MAX_SKIPPED", -1, int),
        min_tests=_env_number("GATE_MIN_TESTS", 1, int),
    )
    passed = all(ok for *_, ok in checks)

    verdict = "PASSED" if passed else "FAILED"
    lines = [
        f"## Quality gate: {verdict}",
        "",
        f"{counts['tests']} tests: {counts['passed']} passed, {counts['failures']} failed, "
        f"{counts['errors']} errors, {counts['skipped']} skipped",
        "",
        "| Check | Threshold | Actual | Result |",
        "|---|---|---|---|",
    ]
    lines += [f"| {name} | {threshold} | {actual} | {'pass' if ok else '**FAIL**'} |" for name, threshold, actual, ok in checks]
    failures = failed_tests(junit_path)
    if failures:
        lines += ["", "Failed tests:", ""] + [f"- `{name}`" for name in failures]
    report = "\n".join(lines)
    print(report)
    write_summary(report)

    if not passed:
        broken = ", ".join(f"{name} {actual} (needs {threshold})" for name, threshold, actual, ok in checks if not ok)
        return _error(f"Gate failed: {broken}", EXIT_FAILED)
    print(f"Quality gate passed (pass rate {pass_rate:.1f}%)")
    return EXIT_PASSED


if __name__ == "__main__":
    sys.exit(main(sys.argv))
