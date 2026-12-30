"""Build the test case list and the coverage matrix from the markers in the tests.

Writes docs/test-cases/test-cases.csv and docs/test-cases/coverage-matrix.md, so neither is ever
edited by hand. Needs only the standard library.

Run from the repo root:  python tools/export_test_cases.py
"""
import ast
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYERS = {"api": "API", "db": "Database", "web": "Web UI", "e2e": "End to end"}
PRIORITY = {"CON": "High", "IDEM": "High", "DB": "Medium", "API": "High", "WEB": "Medium",
            "PAY": "High", "NOTE": "High", "SES": "High", "E2E": "High"}
# The middle part of an ID names the feature: TC-PAY-001 belongs to Payments.
FEATURES = {
    "API": "Login, claims and decisions (API)",
    "WEB": "Login, claims and decisions (web)",
    "DB": "Claims data and constraints",
    "IDEM": "Idempotency (retries)",
    "CON": "Concurrency (same moment)",
    "SES": "Health and logout",
    "POL": "Quotes and policies",
    "SRCH": "Search, sort and pages",
    "NOTE": "Notes",
    "HIST": "History",
    "PAY": "Payments",
    "DASH": "Dashboard totals",
    "E2E": "Whole journeys",
}


def marker_id(decorator):
    """Return the ID from @pytest.mark.tc("ID"), or None for any other decorator."""
    if (
        isinstance(decorator, ast.Call)
        and isinstance(decorator.func, ast.Attribute)
        and decorator.func.attr == "tc"
        and decorator.args
    ):
        return decorator.args[0].value
    return None


def tags_of(node):
    """Return the tags of one test, for example "smoke regression"."""
    names = [d.attr for d in node.decorator_list if isinstance(d, ast.Attribute)]
    # tests/conftest.py makes sure that every numbered test is part of regression.
    return " ".join([name for name in ("smoke", "sanity") if name in names] + ["regression"])


def write_matrix(rows, path):
    """Count the test cases for each feature: per layer and per tag."""
    lines = [
        "# Coverage matrix",
        "",
        "Made by `python tools/export_test_cases.py`. Do not edit it by hand.",
        "",
        "Each number is a count of test cases. A dash means there are none: ask whether that is a",
        "decision or a gap. A high number is not proof of good coverage. See `feature-guide.md`.",
        "",
        "| Feature | API | Database | Web UI | End to end | Smoke | Sanity | Regression |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    areas = sorted({row[0].split("-")[1] for row in rows}, key=lambda a: FEATURES.get(a, a))
    for area in areas + ["TOTAL"]:
        mine = [row for row in rows if area in ("TOTAL", row[0].split("-")[1])]
        counts = [len([r for r in mine if r[2] == layer]) for layer in LAYERS.values()]
        counts += [len([r for r in mine if tag in r[5].split()]) for tag in ("smoke", "sanity", "regression")]
        name = "**Total**" if area == "TOTAL" else FEATURES.get(area, area)
        lines.append(f"| {name} | " + " | ".join(str(n) if n else "-" for n in counts) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def collect():
    rows = []
    for path in sorted((ROOT / "tests").rglob("test_*.py")):
        layer = LAYERS.get(path.parent.name, path.parent.name)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if not isinstance(node, ast.FunctionDef):
                continue
            for decorator in node.decorator_list:
                case_id = marker_id(decorator)
                if case_id:
                    area = case_id.split("-")[1]
                    title = node.name.removeprefix("test_").replace("_", " ").capitalize()
                    rows.append(
                        [case_id, title, layer, PRIORITY.get(area, "Medium"), "Automated", tags_of(node),
                         f"{path.relative_to(ROOT).as_posix()}::{node.name}"]
                    )
    return sorted(rows)


if __name__ == "__main__":
    out = ROOT / "docs" / "test-cases" / "test-cases.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = collect()
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["ID", "Title", "Layer", "Priority", "Type", "Tags", "Automated test"])
        writer.writerows(rows)
    write_matrix(rows, out.with_name("coverage-matrix.md"))
    print(f"Wrote {len(rows)} test cases to {out.relative_to(ROOT)}")
