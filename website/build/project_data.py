"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
POLLOCK = os.environ.get("POLLOCK_REPO", os.path.join(PKG, "..", "..", "cache", "pollock", "repo"))
MEASURES = ["success", "header_precision", "header_recall", "header_f1", "record_precision", "record_recall",
            "record_f1", "cell_precision", "cell_recall", "cell_f1"]
WINDOW = 1024
TAIL = 160
CONTEXT = 120


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def input_hashes():
    out = {}
    for line in open(os.path.join(PKG, "environment", "inputs.sha256")):
        digest, rel = line.split(None, 1)
        out[rel.strip()] = digest
    return out


def verify_clean_rerun():
    validator = os.path.join(PKG, "validate", "compare_rerun.py")
    with tempfile.TemporaryDirectory(prefix="pollock-rerun-") as temp:
        report = os.path.join(temp, "rerun.json")
        subprocess.run(
            [sys.executable, validator, "results/extension", "results/rerun-2/extension", report],
            cwd=PKG,
            check=True,
            capture_output=True,
            text=True,
        )
        rec = json.load(open(report))
    assert rec["matched"] is True and not rec["differences"], "clean rerun did not match"


def rows_by_file():
    rows = {}
    for line in open(os.path.join(PKG, "results", "extension", "progress.jsonl")):
        r = json.loads(line)
        rows.setdefault(r["file"], {})[r["arm"]] = r
    return rows


def dialect_record(d):
    if d is None:
        return None
    return {"delimiter": d[0], "quotechar": d[1], "doublequote": d[2], "escapechar": d[3], "skipinitialspace": d[4]}


def build_case(name, arms, hashes):
    rel = f"polluted_files/csv/{name}"
    path = os.path.join(POLLOCK, rel)
    assert sha256(path) == hashes[rel], f"{rel} differs from environment/inputs.sha256"
    enc = json.load(open(os.path.join(POLLOCK, "polluted_files", "parameters", f"{name}_parameters.json")))["encoding"]
    text = open(path, newline="", encoding=enc).read()
    full, pre = arms["full"], arms["prefix1024"]
    quote = full["dialect"][1]
    first_dq = text.find(quote * 2)
    case = {
        "file": name,
        "group": name.split("_")[0] + "_" + name.split("_")[1],
        "length": len(text),
        "first_doubled_quote": first_dq,
        "window_tail": text[WINDOW - TAIL:WINDOW],
        "dq_context": text[max(0, first_dq - CONTEXT):first_dq + CONTEXT] if first_dq >= 0 else "",
        "dq_context_start": max(0, first_dq - CONTEXT) if first_dq >= 0 else -1,
        "arms": {},
    }
    for arm, r in (("full", full), ("prefix1024", pre)):
        case["arms"][arm] = {"dialect": dialect_record(r["dialect"]), "measures": {m: r["measures"][m] for m in MEASURES},
                             "score": sum(r["measures"].values())}
    case["score_diff"] = case["arms"]["prefix1024"]["score"] - case["arms"]["full"]["score"]
    return case


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    verify_clean_rerun()
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    hashes = input_hashes()
    rows = rows_by_file()
    changed = sorted(f for f, a in rows.items() if a["full"]["dialect"] != a["prefix1024"]["dialect"])
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    assert len(changed) == summary["dialect_changed_files"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "window": WINDOW,
        "measures": MEASURES,
        "cases": [build_case(f, rows[f], hashes) for f in changed],
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
