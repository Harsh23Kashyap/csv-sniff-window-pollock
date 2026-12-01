"""Independent validator for the sniff-window extension.

Reads only raw outputs (results/extension/progress.jsonl, summary.json, converted files),
PROTOCOL.md rules and the authors' public metric code (pollock/metrics.py in the cached
upstream repo). Imports nothing from this package's src/ or scripts/.

Usage: python validate/validate_extension.py [run_dir] [out_json]
"""
import copy
import hashlib
import json
import os
import random
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.join(PKG, "..", "..", "cache", "pollock", "repo")
sys.path.insert(0, REPO)
from pollock import metrics  # authors' code, MIT

MEASURES = ["success", "header_precision", "header_recall", "header_f1", "record_precision",
            "record_recall", "record_f1", "cell_precision", "cell_recall", "cell_f1"]
ARMS = ["full", "prefix1024"]
TOL = 1e-12
CI_TOL = 1e-3  # own bootstrap stream, not the producer's; percentile endpoints compared loosely
MARGIN, FLOOR = 0.02, 10


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def cohort():
    files = sorted(os.listdir(os.path.join(REPO, "polluted_files", "csv")))
    dev = set(random.Random(44).sample(files, 100))
    return [f for f in files if f not in dev], len(files)


def rescore(run_dir, f, arm):
    loaded = os.path.join(run_dir, "loading", arm, f + "_converted.csv")
    clean = os.path.join(REPO, "polluted_files", "clean", f)
    succ = metrics.successful_csv(loaded)
    rest = metrics.header_record_cell_measures_csv(clean, loaded, 1) if succ else [0] * 9
    return [float(succ)] + [float(x) for x in rest]


def bootstrap(d, n=10000, seed=44):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n, len(d)))
    means = d[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def verdict(ci, discordant, mean):
    if -MARGIN < ci[0] and ci[1] < MARGIN:
        return "tie"
    if discordant < FLOOR:
        return "inconclusive"
    if ci[0] > 0:
        return "prefix better"
    if ci[1] < 0:
        return "prefix worse"
    return "inconclusive"


def check(rows, summary, expected, rescored, weights, do_ci=True):
    """Return (checks, recomputed). rows: parsed progress lines in file order."""
    checks = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("line count = 2 x cohort", len(rows) == 2 * len(expected), f"{len(rows)} lines, {len(expected)} files")
    order_ok = all(rows[2 * k]["file"] == expected[k] and rows[2 * k + 1]["file"] == expected[k]
                   and rows[2 * k]["arm"] == "full" and rows[2 * k + 1]["arm"] == "prefix1024"
                   and rows[2 * k]["i"] == k == rows[2 * k + 1]["i"]
                   for k in range(min(len(expected), len(rows) // 2)))
    add("order and pairing match sorted cohort", order_ok and len(rows) == 2 * len(expected))
    members = {r["file"] for r in rows}
    add("membership equals protocol cohort (all files minus seed-44 dev slice)",
        members == set(expected), f"{len(members - set(expected))} extra, {len(set(expected) - members)} missing")
    rng_ok = all(set(r["measures"]) == set(MEASURES) and all(0.0 <= r["measures"][m] <= 1.0 for m in MEASURES)
                 for r in rows)
    add("10 measures per row, each in [0, 1]", rng_ok)

    by = {(r["file"], r["arm"]): r for r in rows}
    mism = []
    for (f, arm), vals in rescored.items():
        r = by.get((f, arm))
        if r is None or any(abs(r["measures"][m] - v) > TOL for m, v in zip(MEASURES, vals)):
            mism.append(f"{f}:{arm}")
    add("measures equal authors' metrics rescored from converted files", not mism,
        f"{len(rescored)} file-arm pairs rescored, {len(mism)} mismatched {mism[:5]}")

    files = sorted({r["file"] for r in rows})
    score = {k: sum(r["measures"][m] for m in MEASURES) for k, r in by.items()}
    rec = {}
    for arm in ARMS:
        s = [score[(f, arm)] for f in files if (f, arm) in score]
        rec[f"{arm}_simple"] = float(np.mean(s)) if s else float("nan")
        w = np.array([weights.get(f, -1) for f in files if (f, arm) in score], dtype=float)
        rec[f"{arm}_weighted"] = float(np.sum(np.array(s) * w / w.sum())) if s else float("nan")
        ok = abs(rec[f"{arm}_simple"] - summary["arms"][arm]["simple"]) <= TOL and \
            abs(rec[f"{arm}_weighted"] - summary["arms"][arm]["weighted"]) <= TOL and \
            summary["arms"][arm]["n_files"] == len(s)
        add(f"{arm} simple, weighted and n match summary", ok,
            f"simple {rec[f'{arm}_simple']:.12f}, weighted {rec[f'{arm}_weighted']:.12f}, n {len(s)}")

    paired = [f for f in files if (f, "full") in score and (f, "prefix1024") in score]
    d = np.array([score[(f, "prefix1024")] - score[(f, "full")] for f in paired])
    mean = float(d.mean())
    nonzero = [f for f, x in zip(paired, d) if x != 0]
    better = int((d > 0).sum())
    worse = int((d < 0).sum())
    changed = [f for f in paired if by[(f, "full")]["dialect"] != by[(f, "prefix1024")]["dialect"]]
    mech = len(set(nonzero) & set(changed))
    p = summary["primary"]
    add("primary mean paired difference matches summary", abs(mean - p["mean_diff"]) <= TOL and p["n_files"] == len(paired),
        f"{mean:.15f} over {len(paired)} files")
    add("identity: mean diff = prefix simple minus full simple",
        abs(mean - (rec["prefix1024_simple"] - rec["full_simple"])) <= 1e-9)
    add("discordant, better, worse counts match", (len(nonzero), better, worse) ==
        (p["discordant"], p["treatment_better"], p["treatment_worse"]), f"{len(nonzero)} = {better} + {worse}")
    add("dialect-changed count matches", len(changed) == summary["dialect_changed_files"], f"{len(changed)}")
    add("mechanism count matches and equals discordant count",
        mech == p["mechanism_nonzero_with_dialect_change"] and mech == len(nonzero), f"{mech} of {len(nonzero)}")
    rec.update({"primary_endpoint": mean, "n_files": len(paired), "discordant": len(nonzero),
                "treatment_better": better, "treatment_worse": worse, "dialect_changed": len(changed),
                "mechanism": mech})
    if do_ci:
        ci = bootstrap(d)
        add("95% bootstrap interval within 1e-3 of summary (independent resample stream)",
            abs(ci[0] - p["ci95"][0]) <= CI_TOL and abs(ci[1] - p["ci95"][1]) <= CI_TOL,
            f"ours [{ci[0]:.6f}, {ci[1]:.6f}] vs [{p['ci95'][0]:.6f}, {p['ci95'][1]:.6f}]")
        v = verdict(ci, len(nonzero), mean)
        add("verdict by protocol rule matches summary", v == p["verdict"], v)
        rec["ci95"] = list(ci)
        rec["verdict"] = v
    return checks, rec


def main(run_rel="results/extension", out_rel="results/extension-validation.json"):
    run_dir = os.path.join(PKG, run_rel)
    prog = os.path.join(run_dir, "progress.jsonl")
    summ = os.path.join(run_dir, "summary.json")
    with open(prog) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(summ) as f:
        summary = json.load(f)
    with open(os.path.join(REPO, "pollock_weights.json")) as f:
        weights = json.load(f)
    expected, n_all = cohort()

    # Input hashes against environment/inputs.sha256.
    bad, n_hash = [], 0
    with open(os.path.join(PKG, "environment", "inputs.sha256")) as f:
        for line in f:
            h, rel = line.split(None, 1)
            n_hash += 1
            if sha(os.path.join(REPO, rel.strip())) != h:
                bad.append(rel.strip())

    # Converted files present for every cohort file and arm.
    missing = [f"{a}/{f}" for a in ARMS for f in expected
               if not os.path.exists(os.path.join(run_dir, "loading", a, f + "_converted.csv"))]

    # Rescore: every file whose dialect differs between arms, plus a seed-7 sample of 100 others.
    by = {(r["file"], r["arm"]): r for r in rows}
    changed = sorted(f for f in expected if by[(f, "full")]["dialect"] != by[(f, "prefix1024")]["dialect"])
    others = random.Random(7).sample(sorted(set(expected) - set(changed)), 100)
    rescored = {(f, a): rescore(run_dir, f, a) for f in changed + others for a in ARMS}

    checks, rec = check(rows, summary, expected, rescored, weights)
    checks.insert(0, {"name": "input hashes match environment/inputs.sha256", "ok": not bad,
                      "detail": f"{n_hash - len(bad)} of {n_hash} match"})
    checks.insert(1, {"name": "converted file exists for every cohort file and arm", "ok": not missing,
                      "detail": f"{2 * len(expected) - len(missing)} of {2 * len(expected)}; cohort {len(expected)} of {n_all}"})

    # Planted corruptions: each must make at least one check fail.
    disc = next(f for f in changed if sum(by[(f, "full")]["measures"].values()) != sum(by[(f, "prefix1024")]["measures"].values()))
    k = expected.index(disc)

    def reorder(r):
        r[0], r[2] = r[2], r[0]
        return r

    def score_change(r):
        r[2 * 500 + 1]["measures"]["cell_f1"] -= 0.001
        return r

    def membership(r):
        r[2 * 10]["file"] = r[2 * 10 + 1]["file"] = "source_extra.csv"
        return r

    def label_flip(r):
        r[2 * k]["arm"], r[2 * k + 1]["arm"] = "prefix1024", "full"
        r[2 * k], r[2 * k + 1] = r[2 * k + 1], r[2 * k]
        return r

    tests = []
    for name, fn in [("reorder two files", reorder), ("score change on one file (cell_f1 - 0.001)", score_change),
                     ("membership change (one file renamed out of cohort)", membership),
                     (f"label flip of arms on discordant file {disc}", label_flip)]:
        bad_checks, _ = check(fn(copy.deepcopy(rows)), summary, expected, rescored, weights, do_ci=False)
        failed = [c["name"] for c in bad_checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    inputs = {os.path.relpath(p, PKG): sha(p) for p in (prog, summ)}
    out = {"validator": "validate/validate_extension.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks), "checks": checks, "corruption_tests": tests,
           "recomputed": rec,
           "scope": f"rescored {len(rescored)} of {2 * len(expected)} file-arm outputs with the authors' metrics.py "
                    f"({len(changed)} dialect-changed files x 2 arms plus 100 random seed-7 files x 2); "
                    "all other checks cover every row"}
    path = os.path.join(PKG, out_rel)
    with open(path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": [t["rejected"] for t in tests]}, indent=1))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
