"""Baseline fidelity check on the development slice (released-output replay plus local load).

1. Load each dev file with the paper's configuration (whole-file sniff) and compare bytes
   with the authors' released loader output.
2. Score our outputs and the released pycsv, pandas and sqlite outputs with pollock/metrics.py
   and compare our per-file measures with the released pycsv_results.csv.
Writes results/baseline/ once; refuses to overwrite.
"""
import csv
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import pollock_pycsv as P

OUT = os.path.join(P.ROOT, "results", "baseline")


def released(sut, f):
    return os.path.join(P.REPO, "results", sut, "polluted_files", "loading", f"{f}_converted.csv")


def released_measures():
    with open(os.path.join(P.REPO, "results", "pycsv", "polluted_files", "pycsv_results.csv")) as fh:
        return {r["file"]: {k: float(r["pycsv_" + k]) for k in P.MEASURES} for r in csv.DictReader(fh)}


def main():
    os.makedirs(OUT, exist_ok=False)
    dev = P.dev_slice()
    rel = released_measures()
    ours, systems, rows = {}, {"pycsv": {}, "pandas": {}, "sqlite": {}}, []
    with tempfile.TemporaryDirectory() as tmp:
        for f in dev:
            text, dialect = P.load(f)
            path = os.path.join(tmp, f)
            with open(path, "w", newline="") as o:
                o.write(text)
            with open(released(f"pycsv", f), newline="") as r:
                same = r.read() == text
            ours[f] = P.score_file(f, path)
            for s in systems:
                systems[s][f] = P.score_file(f, released(s, f))
            diff = max(abs(ours[f][k] - rel[f][k]) for k in P.MEASURES)
            rows.append({"file": f, "bytes_equal_released": same, "max_abs_diff_vs_released_csv": diff,
                         "dialect": dialect, "ours": ours[f]})
    with P_open(os.path.join(OUT, "per_file.jsonl")) as o:
        for r in rows:
            o.write(json.dumps(r) + "\n")
    summary = {
        "dev_files": len(dev), "dev_seed": P.DEV_SEED, "python": sys.version.split()[0],
        "bytes_equal_released": sum(r["bytes_equal_released"] for r in rows),
        "measures_within_1e-9": sum(r["max_abs_diff_vs_released_csv"] <= 1e-9 for r in rows),
        "ours": P.pollock_scores(ours),
        "released_csv_pycsv": P.pollock_scores({f: rel[f] for f in dev}),
        "rescored_released": {s: P.pollock_scores(v) for s, v in systems.items()},
        "per_file_score_sd_ours": _sd([sum(v.values()) for v in ours.values()]),
    }
    with P_open(os.path.join(OUT, "summary.json")) as o:
        json.dump(summary, o, indent=1)
    print(json.dumps(summary, indent=1))


def _sd(xs):
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


def P_open(path):
    return open(path, "x")


if __name__ == "__main__":
    main()
