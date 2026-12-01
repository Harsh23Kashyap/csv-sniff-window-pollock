# Protocol: sniff window and PyCsv's Pollock score

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. Before the seal only the whole-file arm (the paper's configuration) ran, on the 100-file development slice (`results/exposure-ledger.md`). The 1,024-byte arm has not run on any file.

## Question

Does PyCsv's Pollock score depend on how much of the file `csv.Sniffer` sees? The paper sniffs the whole file; the Python 3.10 documentation's Sniffer example sniffs the first 1,024 bytes.

## Hypothesis

Two-sided. The 1,024-byte window changes the detected dialect on some files, and every nonzero per-file score difference occurs on a file whose dialect changed (mechanism). The direction is not predicted: polluted rows outside the window could help the prefix arm, and seeing only about 4 lines could hurt it. Outcomes are told apart by the analysis plan below: prefix better, prefix worse, tie, or inconclusive.

## Data

Pollock benchmark at commit bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc (MIT): 2,289 polluted files plus `source.csv`, with clean ground truth and parameter files. All hashes in `environment/inputs.sha256`. No data is generated or altered.

## Evaluation cohort

Rule fixed now: all 2,290 files minus the development slice, which is `random.Random(44).sample(sorted files, 100)` (`src/pollock_pycsv.py::dev_slice`). That leaves 2,190 files. The precision floor alone needs 324 files (see Analysis plan), but the cohort is not subsampled further: 5 of the 10 pollution types in Table 3 have 1 to 3 files (F0 3, F2 2, S0 2, S2 1, S3 2), so any random subsample would drop whole types, and the full cohort costs about 25 minutes.

## Methods

For each file and each arm, `src/pollock_pycsv.py::load` opens the file with the encoding from its parameters JSON, runs `csv.Sniffer().sniff` on the sample, reads the whole file with that dialect, and writes the rows with the default `csv.writer`; on any exception it writes "Application Error" and the message, as `sut/pycsv/pycsv.py` does. Arms: `full` (sample = whole file) and `prefix1024` (sample = first 1,024 characters of the decoded text). Each output is scored with the authors' `pollock/metrics.py` (10 measures). The detected dialect (delimiter, quote character, doublequote, escape character, skipinitialspace) is recorded per file and arm. Run: `cd toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_extension.py`, which checks this seal, refuses to overwrite `results/extension/`, and runs `scripts/extension_worker.py` once with a gzip receipt.

## Control

The `full` arm, the paper's own PyCsv configuration, run in the same process on the same files and interpreter. Both arms see identical inputs, so the control is equally informed; the only difference is the sniff sample.

## Primary endpoint

Mean paired per-file difference in file score (sum of the 10 measures, range 0 to 10), `prefix1024` minus `full`, over the 2,190 cohort files, with a 95% bootstrap interval. Numerical target for a tie: interval inside plus or minus 0.02 points.

## Analysis plan

- Independent unit: the file. Files from the same pollution type share a generator but are scored independently; no clustering correction is applied, and per-type means are reported as a secondary measure so that clustering is visible.
- Minimum detectable effect: per-file score SD on the dev slice is 0.161 (`results/power-check.json`). Bounding the paired-difference SD by twice that (0.321) and using 2.8 for two-sided alpha 0.05 at 80% power, the MDE at 2,190 files is 0.019 points; 324 files would give 0.05. The same bound gives an MDE of 0.090 at 100 files, below the dev-slice gaps of 0.172 (Pandas minus PyCsv) and 0.235 (SQLite minus PyCsv), so the design resolves the paper's ordering at the slice size.
- Discordant-pair floor: at least 10 files with a nonzero difference before any direction is claimed; fewer gives "inconclusive" unless the tie rule holds.
- Equivalence margin: 0.02 points.
- Method: percentile bootstrap over files, 10,000 resamples, seed 44 (`src/analysis.py`). Verdict rule as coded in `analysis.verdict`: tie if the interval is inside the margin; else inconclusive below the discordant floor; else the sign of an interval that excludes 0; else inconclusive.
- Mechanism check: count of nonzero-difference files with a changed dialect must equal the count of nonzero-difference files. Any exception is reported file by file.

## Secondary measures

- Simple and weighted Pollock score of each arm over the cohort (`pollock_weights.json`, normalised over cohort files).
- Number of files whose dialect changed between arms.
- Per pollution group (table, inconsistent, structural, as in `evaluate.py::SUB_MEASURES`): mean success, header F1, record F1, cell F1 per arm. Computed from `progress.jsonl` after the run.

## Costs

About 25 minutes of one CPU core, about 96 MB of outputs, no network, no model, no paid service.

## Rerun tolerance

Both arms are deterministic. A clean rerun in a fresh venv from `uv.lock` must give identical dialects and per-file measures, and the primary mean and interval equal to 1e-12. Timings are not compared.

## Failure handling

A crash or a broken seal keeps the partial `results/extension/` with its receipt; the fix goes in `AMENDMENT-1.md` and the rerun writes to a new directory. A failed mechanism check is reported as a finding, not fixed after the fact. A result outside expectation is reported as is.

## Validation scope

A separate validator, written later by another agent, recomputes the file scores, the paired mean, the interval and the mechanism count from `progress.jsonl` and the converted files, without importing `src/` or `scripts/`. It does not re-derive the authors' metric code.

## Unrun

- The sealed extension (both arms on 2,190 files): `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- A full 2,290-file reproduction of Table 6's 9.72 / 9.43 with our loader (only the 100-file slice ran).
- Inspection of 33 of the 34 dev files whose released output differs from ours in content.
- The oracle-dialect ceiling and the Python version comparison (IDEAS.md candidates 2 and 3).
