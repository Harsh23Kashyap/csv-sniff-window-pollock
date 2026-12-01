"""Sealed runner: checks the protocol seal, then runs the worker once with a gzip receipt.

Usage: python scripts/run_extension.py [results/extension]
Refuses to start if the seal is broken or the output directory already exists.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity


def main(out_rel="results/extension"):
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal broken, refusing to run: {changed}")
    out = os.path.join(PKG, out_rel)
    if os.path.exists(out):
        sys.exit(f"{out_rel} exists; results are never overwritten (write an AMENDMENT and use a new directory)")
    os.makedirs(out)
    rec = integrity.run_with_receipt([sys.executable, os.path.join(HERE, "extension_worker.py"), out],
                                     os.path.join(out, "receipt.json.gz"), cwd=PKG, timeout=7200)
    print("exit", rec["returncode"], "seconds", rec["seconds"])
    sys.exit(0 if rec["returncode"] == 0 else 1)


if __name__ == "__main__":
    main(*sys.argv[1:])
