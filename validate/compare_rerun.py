"""Compare the clean rerun with the original run by PROTOCOL.md's rerun tolerance.

Exact: line order, file, arm, dialect and converted-file bytes. Tolerance 1e-12: per-file
measures and summary numbers (mean, interval, simple, weighted). Exact: counts and verdict.
Timings are not compared. Imports nothing from src/ or scripts/.

Usage: python validate/compare_rerun.py results/extension results/rerun/extension
"""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-12


def load(d):
    with open(os.path.join(PKG, d, "progress.jsonl")) as f:
        rows = [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(PKG, d, "summary.json")) as f:
        return rows, json.load(f)


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def walk(a, b, path, diffs):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            walk(a.get(k), b.get(k), f"{path}.{k}", diffs)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", diffs)
    elif isinstance(a, float) or isinstance(b, float):
        if not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= TOL):
            diffs.append({"field": path, "original": a, "rerun": b})
    elif a != b:
        diffs.append({"field": path, "original": a, "rerun": b})


def main(orig, new, out_rel="results/rerun.json", command=""):
    r0, s0 = load(orig)
    r1, s1 = load(new)
    diffs = []
    if len(r0) != len(r1):
        diffs.append({"field": "progress.jsonl line count", "original": len(r0), "rerun": len(r1)})
    for a, b in zip(r0, r1):
        walk(a, b, f"progress[{a['file']}:{a['arm']}]", diffs)
    walk(s0, s1, "summary", diffs)
    bytes_diff, n_files = [], 0
    for arm in ("full", "prefix1024"):
        d0 = os.path.join(PKG, orig, "loading", arm)
        d1 = os.path.join(PKG, new, "loading", arm)
        names = sorted(set(os.listdir(d0)) | set(os.listdir(d1)))
        for n in names:
            n_files += 1
            p0, p1 = os.path.join(d0, n), os.path.join(d1, n)
            if not (os.path.exists(p0) and os.path.exists(p1)) or sha(p0) != sha(p1):
                bytes_diff.append(f"{arm}/{n}")
    if bytes_diff:
        diffs.append({"field": "converted file bytes", "original": "", "rerun": f"{len(bytes_diff)} of {n_files} differ: {bytes_diff[:10]}"})
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/.venv from uv.lock, CPython 3.10.20), no new build; "
                          "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, fresh MPLCONFIGDIR; new output directory",
           "commands": [command],
           "compared": ["progress.jsonl: order, file, arm, i, dialect (exact), 10 measures (1e-12)",
                        "summary.json: every field (floats 1e-12, counts and verdict exact)",
                        f"converted file bytes, sha256, {n_files} files over 2 arms"],
           "excluded_fields": ["timings", "receipt.json.gz"],
           "tolerances": {"floats": TOL, "dialect, counts, verdict, bytes": "exact"},
           "rows_compared": len(r0),
           "matched": not diffs, "differences": diffs[:50]}
    with open(os.path.join(PKG, out_rel), "x") as f:
        json.dump(rec, f, indent=1)
    print("matched", rec["matched"], "differences", len(diffs))


if __name__ == "__main__":
    main(*sys.argv[1:])
