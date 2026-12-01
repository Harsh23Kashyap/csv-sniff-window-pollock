"""Accept a case export from the file inspector only if it matches the bundled data.json exactly.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json"),
                os.path.join(HERE, "..", "data.json")]


def check(export, data):
    problems = []
    if export.get("schema") != 1:
        problems.append("schema is not 1")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the bundled data")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    ids = export.get("claim_ids") or []
    if not ids or not set(ids) <= known:
        problems.append(f"claim ids {ids} not all in data")
    cases = {c["file"]: c for c in data["cases"]}
    case = export.get("case") or {}
    src = cases.get(case.get("file"))
    if src is None:
        return problems + [f"case file {case.get('file')!r} is not one of the {len(cases)} bundled cases"]
    for arm in ("full", "prefix1024"):
        got = (case.get("arms") or {}).get(arm) or {}
        if got.get("dialect") != src["arms"][arm]["dialect"]:
            problems.append(f"{arm} dialect differs")
        if got.get("measures") != src["arms"][arm]["measures"]:
            problems.append(f"{arm} measures differ")
    try:
        recomputed = sum(case["arms"]["prefix1024"]["measures"].values()) - sum(case["arms"]["full"]["measures"].values())
    except (KeyError, TypeError, AttributeError):
        return problems + ["measures missing"]
    if abs(recomputed - case.get("score_diff", float("nan"))) > 1e-9:
        problems.append(f"score_diff {case.get('score_diff')} does not equal recomputed {recomputed}")
    if case.get("first_doubled_quote") != src["first_doubled_quote"] or case.get("window") != data["window"]:
        problems.append("window or first doubled quote offset differs")
    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    export = json.load(open(sys.argv[1]))
    path = sys.argv[2] if len(sys.argv) > 2 else next((p for p in DEFAULT_DATA if os.path.exists(p)), None)
    if path is None:
        print("FAIL no data.json found")
        sys.exit(2)
    problems = check(export, json.load(open(path)))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", export.get("case", {}).get("file"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
