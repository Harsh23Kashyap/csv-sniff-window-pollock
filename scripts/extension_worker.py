"""Worker for the sealed run. Call only through scripts/run_extension.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import analysis
import pollock_pycsv as P

ARMS = {"full": None, "prefix1024": 1024}


def main(out):
    files = P.evaluation_cohort()
    scores = {a: {} for a in ARMS}
    dialects = {a: {} for a in ARMS}
    with open(os.path.join(out, "progress.jsonl"), "x") as prog:
        for i, f in enumerate(files):
            for arm, nbytes in ARMS.items():
                text, dialect = P.load(f, nbytes)
                path = os.path.join(out, "loading", arm, f"{f}_converted.csv")
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "x", newline="") as o:
                    o.write(text)
                m = P.score_file(f, path)
                scores[arm][f] = m
                dialects[arm][f] = dialect
                prog.write(json.dumps({"i": i, "file": f, "arm": arm, "dialect": dialect, "measures": m}) + "\n")
            prog.flush()
    control = {f: sum(v.values()) for f, v in scores["full"].items()}
    treatment = {f: sum(v.values()) for f, v in scores["prefix1024"].items()}
    changed = {f: dialects["full"][f] != dialects["prefix1024"][f] for f in files}
    summary = {
        "cohort": "all files minus the 100-file dev slice (seed 44)",
        "python": sys.version.split()[0],
        "arms": {a: P.pollock_scores(scores[a]) for a in ARMS},
        "dialect_changed_files": sum(changed.values()),
        "primary": analysis.paired_summary(control, treatment, changed),
    }
    with open(os.path.join(out, "summary.json"), "x") as o:
        json.dump(summary, o, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
