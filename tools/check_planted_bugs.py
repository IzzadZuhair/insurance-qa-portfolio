"""Prove that the API tests catch every planted bug, and nothing else breaks.

Runs tests/api against the buggy build (PLANTED_BUGS=1) and exits 0 only if exactly the
expected tests fail, each because of an assertion. A server that does not start, a crash,
a missed bug or an unrelated failure all make this check fail.

Usage: python tools/check_planted_bugs.py
"""
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "junit-planted.xml"

# Keep in step with docs/bugs/README.md.
EXPECTED = {
    "test_amount_one_above_coverage_limit_is_rejected": "PB-1, TC-API-013",
    "test_approve_and_reject_at_the_same_time_only_one_wins": "PB-2, TC-CON-001",
    "test_five_parallel_approvals_only_one_succeeds": "PB-2, TC-CON-002",
    "test_price_at_the_edges_of_each_age_group": "PB-3, TC-POL-003",
    "test_another_customer_cannot_read_notes": "PB-4, TC-NOTE-002",
    "test_totals_follow_a_claim_from_start_to_payment": "PB-5, TC-DASH-001",
}


def find_problems(report: Path) -> list[str]:
    """Return the reasons why this test report does not prove that the bugs were caught."""
    problems = []
    caught = set()
    for case in ET.parse(report).getroot().iter("testcase"):
        full_name = case.get("name", "")
        name = full_name.split("[")[0]  # drop the parameters: one failing attempt is enough
        if case.find("error") is not None:
            problems.append(f"{full_name}: error in setup or teardown, not a test failure")
        failure = case.find("failure")
        if failure is None:
            continue
        message = failure.get("message", "")
        if not message.startswith(("assert ", "AssertionError")):
            problems.append(f"{full_name}: crashed instead of failing an assertion: {message[:120]}")
        elif name in EXPECTED:
            caught.add(name)
        else:
            problems.append(f"{full_name}: failed, but no planted bug explains it")
    for name, ids in EXPECTED.items():
        if name not in caught:
            problems.append(f"{name}: did not catch its planted bug ({ids})")
    return problems


def main() -> int:
    REPORT.unlink(missing_ok=True)  # never judge a report from an earlier run
    env = {**os.environ, "PLANTED_BUGS": "1"}
    env.pop("BASE_URL", None)  # always start our own buggy build
    subprocess.run(
        [sys.executable, "-m", "pytest", "tests/api", "-q", "--tb=no", f"--junitxml={REPORT}"],
        cwd=ROOT,
        env=env,
    )
    if not REPORT.exists():
        print("FAIL: pytest did not write a report")
        return 1
    problems = find_problems(REPORT)
    if problems:
        print("FAIL: the planted bugs were not cleanly detected")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("OK: every planted bug was caught by the expected tests")
    for name, ids in EXPECTED.items():
        print(f"  - {ids}: {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
