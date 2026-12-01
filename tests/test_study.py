import os
import subprocess
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import analysis
import pollock_pycsv as P


def test_dev_and_cohort_partition_the_benchmark():
    dev, cohort = set(P.dev_slice()), set(P.evaluation_cohort())
    assert len(dev) == 100 and not dev & cohort
    assert dev | cohort == set(P.all_files())


def test_full_sniff_source_file_loads():
    text, dialect = P.load("source.csv")
    assert dialect is not None and dialect[0] == ","
    assert text.count("\r\n") == 84


def test_prefix_sniff_uses_only_the_prefix(monkeypatch):
    seen = {}
    real = P.csv.Sniffer.sniff

    def spy(self, sample, delimiters=None):
        seen["n"] = len(sample)
        return real(self, sample, delimiters)

    monkeypatch.setattr(P.csv.Sniffer, "sniff", spy)
    P.load("source.csv", 1024)
    assert seen["n"] == 1024


def test_identical_arms_give_tie():
    c = {f"f{i}": 9.9 for i in range(50)}
    r = analysis.paired_summary(c, dict(c), {f: False for f in c})
    assert r["mean_diff"] == 0 and r["discordant"] == 0 and r["verdict"] == "tie"


def test_few_discordant_files_is_not_a_direction():
    c = {f"f{i}": 9.0 for i in range(100)}
    t = dict(c, f0=10.0, f1=10.0, f2=10.0)
    assert analysis.paired_summary(c, t, {f: True for f in c})["verdict"] == "inconclusive"


def test_mismatched_arms_rejected():
    with pytest.raises(ValueError):
        analysis.paired_summary({"a": 1.0}, {"b": 1.0}, {"a": False})


def test_runner_refuses_without_valid_seal_or_existing_output(tmp_path):
    runner = os.path.join(PKG, "scripts", "run_extension.py")
    existing = os.path.relpath(os.path.join(PKG, "results"), PKG)
    proc = subprocess.run([sys.executable, runner, existing], capture_output=True, text=True)
    assert proc.returncode != 0
    assert "seal" in proc.stderr or "never overwritten" in proc.stderr or "No such file" in proc.stderr
