"""Build docs/test-cases/test-cases.csv from the @pytest.mark.tc(...) markers. Needs only the standard library.

Run from the repo root:  python tools/export_test_cases.py
"""
import ast
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYERS = {"api": "API", "db": "Database", "web": "Web UI"}
PRIORITY = {"CON": "High", "IDEM": "High", "DB": "Medium", "API": "High", "WEB": "Medium"}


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
                        [case_id, title, layer, PRIORITY.get(area, "Medium"), "Automated",
                         f"{path.relative_to(ROOT).as_posix()}::{node.name}"]
                    )
    return sorted(rows)


if __name__ == "__main__":
    out = ROOT / "docs" / "test-cases" / "test-cases.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = collect()
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["ID", "Title", "Layer", "Priority", "Type", "Automated test"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} test cases to {out.relative_to(ROOT)}")
