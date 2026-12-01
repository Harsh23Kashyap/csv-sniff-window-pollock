"""Secondary measures from results/extension/progress.jsonl (PROTOCOL.md, Secondary measures).

Per pollution group (regexes copied from evaluate.py::SUB_MEASURES at commit bd2a646f) and arm:
mean success, header F1, record F1, cell F1. Also lists the files whose dialect changed and
the files with a nonzero file-score difference, grouped by file-name prefix.
Writes results/extension-groups.json in exclusive mode.
"""
import json
import os
import re
from collections import Counter

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUB_MEASURES = {"table": "file_double.*|file_header.*|file_no.*|file_one.*|file_multi.*|file_preamble.*",
                "inconsistent": "%row_less.*|row_more",
                "structural": "file_field.*|row_field.*|file_quote.*|file_record_delimiter.*|row_extra_quote.*|file_escape.*"}
GROUP_MEASURES = ["success", "header_f1", "record_f1", "cell_f1"]


def prefix(f):
    return "_".join(f.split("_")[:2])


def main():
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results/extension/progress.jsonl"))]
    by = {}
    for r in rows:
        by.setdefault(r["arm"], {})[r["file"]] = r
    files = sorted(by["full"])
    groups = {}
    for g, pat in SUB_MEASURES.items():
        members = [f for f in files if re.search(pat, f)]
        groups[g] = {"n_files": len(members)}
        for arm in by:
            groups[g][arm] = {m: sum(by[arm][f]["measures"][m] for f in members) / len(members) for m in GROUP_MEASURES}
    score = {arm: {f: sum(by[arm][f]["measures"].values()) for f in files} for arm in by}
    nonzero = [f for f in files if abs(score["prefix1024"][f] - score["full"][f]) > 1e-12]
    changed = [f for f in files if by["full"][f]["dialect"] != by["prefix1024"][f]["dialect"]]
    out = {
        "source": "results/extension/progress.jsonl",
        "groups": groups,
        "dialect_changed": len(changed),
        "nonzero_diff": len(nonzero),
        "changed_without_score_change": [f for f in changed if f not in nonzero],
        "nonzero_without_dialect_change": [f for f in nonzero if f not in changed],
        "nonzero_by_prefix": dict(Counter(prefix(f) for f in nonzero).most_common()),
        "application_errors": {arm: sum(1 for f in files if by[arm][f]["dialect"] is None) for arm in by},
    }
    with open(os.path.join(PKG, "results/extension-groups.json"), "x") as o:
        json.dump(out, o, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
