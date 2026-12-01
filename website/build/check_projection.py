"""Compare every field in dist/data.json back to claims.json, results/ and the input files. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project_data as P

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(P.PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    rows = P.rows_by_file()
    hashes = P.input_hashes()
    changed = sorted(f for f, a in rows.items() if a["full"]["dialect"] != a["prefix1024"]["dialect"])
    if [c["file"] for c in data["cases"]] != changed:
        problems.append("case list differs from dialect-changed files in progress.jsonl")
    for case in data["cases"]:
        want = P.build_case(case["file"], rows[case["file"]], hashes)
        if json.dumps(want, sort_keys=True) != json.dumps(case, sort_keys=True):
            problems.append(f"case {case['file']} differs from results")
    nonzero = [c for c in data["cases"] if abs(c["score_diff"]) > 1e-12]
    summary = json.load(open(os.path.join(P.PKG, "results", "extension", "summary.json")))["primary"]
    if len(nonzero) != summary["discordant"]:
        problems.append(f"{len(nonzero)} cases with a score change, summary says {summary['discordant']}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print(f"projection check {'FAIL' if problems else 'PASS'}: {len(data['claims'])} claims, {len(data['cases'])} cases")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
