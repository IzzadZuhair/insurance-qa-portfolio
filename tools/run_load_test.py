"""Run one performance test: start the app, put load on it with JMeter, then judge the result.

    python tools/run_load_test.py quick          30 seconds; try this first
    python tools/run_load_test.py stress         any name from TESTS below
    python tools/run_load_test.py race --bugs    the build with planted bugs; this must fail

Needs Java and JMeter (see tests/performance/README.md). The app gets a throwaway SQLite database,
or the one in TEST_DATABASE_URL. Results go to reports/performance/<test>/, or <test>-bugs/.

JMeter knows how fast the answers were. It does not know whether the data is right, so this script
also looks in the database afterwards. It exits with 1 if a limit or a data rule is broken.
"""
import argparse
import csv
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import requests
from sqlalchemy import func, insert, select
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.api.db import make_engine  # noqa: E402
from app.api.models import Claim, ClaimEvent  # noqa: E402

# The limits were chosen before the first run, not fitted to the results.
MAX_P95_MS = 500
MAX_ERROR_PERCENT = 1.0

# submitters: customers who send claims. readers: adjusters who open the list and the dashboard.
# ramp and duration are in seconds. "judge" says which part of the run must stay within the limits:
#   "all" = the whole run, "end" = the last fifth (did it recover?), None = we only want to learn.
TESTS = {
    "quick": dict(submitters=5, readers=10, ramp=5, duration=30, judge="all"),
    "baseline": dict(submitters=1, readers=1, ramp=1, duration=60, judge="all"),
    "load-submit": dict(submitters=100, readers=0, ramp=30, duration=300, judge="all"),
    "load-read": dict(submitters=0, readers=200, ramp=30, duration=120, judge="all"),
    "stress": dict(submitters=100, readers=300, ramp=120, duration=150, judge=None),
    "spike": dict(submitters=5, readers=15, ramp=5, duration=100, judge="end",
                  spike_users=200, spike_delay=30, spike_duration=20),
    "soak": dict(submitters=10, readers=20, ramp=10, duration=600, judge="all"),
}
RACE_USERS = 20
RACE_CLAIMS = 200  # each claim is approved and rejected at the same moment
EXISTING_CLAIMS = 2000  # an empty database is always fast, so start with some data


# ---------- start and stop things ----------
def find_jmeter() -> str:
    home = os.getenv("JMETER_HOME")
    name = "jmeter.bat" if os.name == "nt" else "jmeter"
    path = str(Path(home) / "bin" / name) if home else shutil.which("jmeter")
    if not path or not Path(path).exists():
        sys.exit("JMeter was not found. See tests/performance/README.md, 'Install once'.")
    return path


def start_app(db_url: str, bugs: bool, log) -> tuple[subprocess.Popen, int]:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "DATABASE_URL": db_url, "TESTER_TOOLS": "0",
           "PLANTED_BUGS": "1" if bugs else "0"}
    command = [sys.executable, "-m", "uvicorn", "app.api.main:app", "--port", str(port),
               "--log-level", "warning"]
    app = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=log)
    for _ in range(100):
        try:
            if requests.get(f"http://127.0.0.1:{port}/health", timeout=1).ok:
                return app, port
        except requests.RequestException:
            time.sleep(0.2)
    app.terminate()
    sys.exit("The app did not start. Read server.log in the report folder.")


def stop_app(app: subprocess.Popen) -> None:
    app.terminate()
    try:
        app.wait(timeout=10)
    except subprocess.TimeoutExpired:
        app.kill()  # an app that froze under load does not stop politely
        app.wait()


def run_jmeter(plan: str, port: int, out: Path, settings: dict) -> list[dict]:
    """Run JMeter without its window and return one dictionary per request."""
    results = out / "results.jtl"
    command = [find_jmeter(), "-n", "-t", str(ROOT / "tests" / "performance" / plan),
               "-l", str(results), "-j", str(out / "jmeter.log"), "-e", "-o", str(out / "html"),
               f"-Jport={port}", *[f"-J{name}={value}" for name, value in settings.items()]]
    env = {**os.environ, "HEAP": "-Xms256m -Xmx512m"}  # enough here, and kind to an 8 GB laptop
    subprocess.run(command, check=True, env=env)
    with open(results, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


# ---------- numbers ----------
def percentile(values: list[int], percent: int) -> int:
    """95 gives the time that 95 of 100 requests stayed at or under."""
    ordered = sorted(values)
    position = -(-len(ordered) * percent // 100)  # round up
    return ordered[max(position, 1) - 1]


def summarise(samples: list[dict]) -> dict:
    times = [int(s["elapsed"]) for s in samples]
    starts = [int(s["timeStamp"]) for s in samples]
    ends = [start + elapsed for start, elapsed in zip(starts, times)]
    errors = sum(s["success"] != "true" for s in samples)
    return {
        "requests": len(samples),
        "per_second": len(samples) * 1000 / max(max(ends) - min(starts), 1),
        "p50": percentile(times, 50),
        "p95": percentile(times, 95),
        "max": max(times),
        "error_percent": 100 * errors / len(samples),
    }


def group_by_label(samples: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for sample in samples:
        groups.setdefault(sample["label"], []).append(sample)
    return groups


def split_by_time(samples: list[dict], parts: int = 10) -> list[list[dict]]:
    """Cut the run into equal pieces of time, to see how it changed along the way."""
    starts = [int(s["timeStamp"]) for s in samples]
    first, length = min(starts), (max(starts) - min(starts)) / parts or 1
    pieces: list[list[dict]] = [[] for _ in range(parts)]
    for sample, start in zip(samples, starts):
        pieces[min(int((start - first) / length), parts - 1)].append(sample)
    return pieces


def row(name: str, s: dict) -> str:
    return (f"| {name} | {s['requests']} | {s['per_second']:.1f} | {s['p50']} | {s['p95']} "
            f"| {s['max']} | {s['error_percent']:.2f} |")


HEADER = "| {} | Requests | Per second | p50 ms | p95 ms | Max ms | Errors % |\n" + "| --- " * 7 + "|"


def check_limits(samples: list[dict]) -> list[str]:
    problems = []
    for label, group in group_by_label(samples).items():
        s = summarise(group)
        if s["p95"] > MAX_P95_MS:
            problems.append(f"{label}: p95 is {s['p95']} ms, the limit is {MAX_P95_MS} ms")
        if s["error_percent"] > MAX_ERROR_PERCENT:
            problems.append(f"{label}: {s['error_percent']:.2f}% errors, the limit is {MAX_ERROR_PERCENT}%")
    return problems


# ---------- the tests ----------
def load_test(name: str, db: Session, port: int, out: Path) -> tuple[list[str], list[str]]:
    """Return the report lines and the problems."""
    settings = {key: value for key, value in TESTS[name].items() if key != "judge"}
    judge = TESTS[name]["judge"]
    db.execute(insert(Claim), [{"policy_id": 1, "amount": 100, "reason": "already there"}
                               for _ in range(EXISTING_CLAIMS)])
    db.commit()
    run_id = f"load-{uuid.uuid4()}"  # marks the claims of this run
    samples = run_jmeter("claims_load.jmx", port, out, {**settings, "run_id": run_id})

    lines = [HEADER.format("Request")]
    lines += [row(label, summarise(group)) for label, group in sorted(group_by_label(samples).items())]
    lines += ["", "Over time (active users in brackets):", "", HEADER.format("Part of the run")]
    pieces = split_by_time(samples)
    first_bad = None
    for number, piece in enumerate(pieces, start=1):
        if piece:
            users = max(int(s["allThreads"]) for s in piece)
            part = f"{number} of {len(pieces)} ({users})"
            lines.append(row(part, summarise(piece)))
            if first_bad is None and check_limits(piece):
                first_bad = part
    lines += ["", f"First part outside the limits: {first_bad or 'none'}."]

    problems = []
    if judge == "all":
        problems = check_limits(samples)
    elif judge == "end":
        problems = check_limits(pieces[-2] + pieces[-1])

    # Every claim that was confirmed with 201 must be in the database, and nothing extra.
    sent = [s for s in samples if s["label"] == "Submit claim"]
    confirmed = sum(s["responseCode"] == "201" for s in sent)
    stored = db.scalar(select(func.count()).select_from(Claim).where(Claim.reason == run_id))
    lines += ["", f"Claims confirmed with 201: {confirmed}. Claims in the database: {stored}."]
    # If the client gave up waiting, the server may still have saved the claim. That is no data loss.
    unanswered = len(sent) - confirmed
    if not confirmed <= stored <= confirmed + unanswered:
        problems.append(f"{confirmed} claims were confirmed but {stored} are in the database")
    return lines, problems


def race_test(db: Session, port: int, out: Path) -> tuple[list[str], list[str]]:
    claims = [Claim(policy_id=1, amount=100, reason="race") for _ in range(RACE_CLAIMS)]
    db.add_all(claims)
    db.commit()
    ids = [claim.id for claim in claims]
    decisions = out / "decisions.csv"
    decisions.write_text("".join(f"{i},approve\n{i},reject\n" for i in ids), encoding="utf-8")
    samples = run_jmeter("decision_race.jmx", port, out,
                         {"users": RACE_USERS, "decisions_file": decisions.as_posix()})

    codes = [s["responseCode"] for s in samples if s["label"] == "Decide claim"]
    won, refused = codes.count("200"), codes.count("409")
    rows = db.execute(
        select(ClaimEvent.claim_id, func.count())
        .where(ClaimEvent.claim_id.in_(ids), ClaimEvent.event.in_(["APPROVED", "REJECTED"]))
        .group_by(ClaimEvent.claim_id)
    ).all()
    decided_once = sum(count == 1 for _, count in rows)
    lines = [f"{RACE_CLAIMS} claims, each approved and rejected at the same moment by "
             f"{RACE_USERS} users.", "",
             f"Answers: {won} x 200, {refused} x 409, {len(codes) - won - refused} other.",
             f"Claims with exactly one decision in the history: {decided_once}."]
    problems = []
    if (won, refused, len(codes)) != (RACE_CLAIMS, RACE_CLAIMS, 2 * RACE_CLAIMS):
        problems.append(f"expected {RACE_CLAIMS} x 200 and {RACE_CLAIMS} x 409")
    if decided_once != RACE_CLAIMS:
        problems.append(f"{RACE_CLAIMS - decided_once} claims do not have exactly one decision")
    return lines, problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("test", choices=[*TESTS, "race"])
    parser.add_argument("--bugs", action="store_true", help="switch on the planted bugs")
    options = parser.parse_args()
    find_jmeter()  # stop early if it is missing

    out = ROOT / "reports" / "performance" / (options.test + ("-bugs" if options.bugs else ""))
    shutil.rmtree(out, ignore_errors=True)  # JMeter refuses to write into an old report
    out.mkdir(parents=True)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        db_url = os.getenv("TEST_DATABASE_URL") or f"sqlite:///{Path(folder).as_posix()}/load.db"
        engine = make_engine(db_url)
        with open(out / "server.log", "w", encoding="utf-8") as log:
            app, port = start_app(db_url, options.bugs, log)
            try:
                with Session(engine, expire_on_commit=False) as db:
                    if options.test == "race":
                        lines, problems = race_test(db, port, out)
                    else:
                        lines, problems = load_test(options.test, db, port, out)
            finally:
                stop_app(app)
                engine.dispose()

    database = "PostgreSQL" if db_url.startswith("postgresql") else "SQLite"
    no_limit = options.test in TESTS and TESTS[options.test]["judge"] is None
    note = " (data rules only, this test has no speed limit)" if no_limit else ""
    verdict = ["", "Result: " + ("FAIL" if problems else "PASS") + note, *[f"- {p}" for p in problems]]
    report = "\n".join([f"## {options.test} ({database})", "", *lines, *verdict, ""])
    (out / "summary.md").write_text(report, encoding="utf-8")
    print(f"\n{report}\nCharts: {out / 'html' / 'index.html'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
