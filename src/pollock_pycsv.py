"""PyCsv loader and Pollock scoring for this study.

The loader reimplements sut/pycsv/pycsv.py from HPI-Information-Systems/Pollock
(commit bd2a646f, MIT License, Copyright (c) 2022 Gerardo Vitagliano) without the
Docker paths and timing loop, and adds one switch: how many bytes csv.Sniffer sees.
Scoring calls the repository's own pollock/metrics.py, imported from the cache clone.
"""
import csv
import io
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("POLLOCK_REPO", os.path.join(ROOT, "..", "..", "cache", "pollock", "repo"))
DATA = os.path.join(REPO, "polluted_files")
DEV_SEED = 44
DEV_SIZE = 100
MEASURES = ["success", "header_precision", "header_recall", "header_f1", "record_precision",
            "record_recall", "record_f1", "cell_precision", "cell_recall", "cell_f1"]


def all_files():
    return sorted(f for f in os.listdir(os.path.join(DATA, "csv")) if f.endswith(".csv"))


def dev_slice():
    return sorted(random.Random(DEV_SEED).sample(all_files(), DEV_SIZE))


def evaluation_cohort():
    dev = set(dev_slice())
    return [f for f in all_files() if f not in dev]


def load(filename, sniff_bytes=None):
    """Return (converted_text, dialect_tuple). sniff_bytes=None sniffs the whole file, as the paper does."""
    with open(os.path.join(DATA, "parameters", f"{filename}_parameters.json")) as jf:
        encoding = json.load(jf)["encoding"]
    out = io.StringIO(newline="")
    try:
        with open(os.path.join(DATA, "csv", filename), newline="", encoding=encoding) as f:
            text = f.read()
            sample = text if sniff_bytes is None else text[:sniff_bytes]
            dialect = csv.Sniffer().sniff(sample)
            f.seek(0)
            rows = list(csv.reader(f, dialect))
        csv.writer(out).writerows(rows)
        key = (dialect.delimiter, dialect.quotechar, dialect.doublequote, dialect.escapechar, dialect.skipinitialspace)
        return out.getvalue(), key
    except Exception as e:
        return "Application Error\n" + str(e), None


def _metrics():
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    import pollock.metrics as m
    return m


def score_file(filename, loaded_path):
    """The ten Pollock measures for one loaded file, computed by the authors' metrics module."""
    m = _metrics()
    succ = m.successful_csv(loaded_path)
    rest = m.header_record_cell_measures_csv(os.path.join(DATA, "clean", filename), loaded_path) if succ else [0] * 9
    return dict(zip(MEASURES, [float(succ)] + [float(v) for v in rest]))


def weights():
    with open(os.path.join(REPO, "pollock_weights.json")) as f:
        return json.load(f)


def pollock_scores(per_file):
    """per_file: {filename: {measure: value}}. Returns simple and weighted score over these files."""
    names = sorted(per_file)
    simple = sum(sum(per_file[n][k] for n in names) / len(names) for k in MEASURES)
    w = weights()
    total = sum(w.get(n, -1) for n in names)
    weighted = sum(sum(per_file[n].values()) * w.get(n, -1) / total for n in names)
    return {"n_files": len(names), "simple": simple, "weighted": weighted}
