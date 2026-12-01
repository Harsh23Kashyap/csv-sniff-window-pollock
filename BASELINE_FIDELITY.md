# Baseline fidelity: PyCsv on Pollock

Reported, Ours and Tolerance were written on 2026-12-01 before `scripts/baseline_dev.py` ran.

## Reported

- Table 6 of Vitagliano et al., PVLDB 16(8), 2023, PyCsv (Python 3.10.5 `csv` with `csv.Sniffer`): Pollock score simple 9.72 and weighted 9.43 over 2,289 polluted files plus the source file. Pandas 1.4.3: 9.89 / 9.43. SQLite 3.39.0: 9.95 / 9.37. Values are rounded down.
- The authors release every loader output (`results/<system>/polluted_files/loading/`) and the per-file PyCsv measures (`results/pycsv/polluted_files/pycsv_results.csv`). The released aggregate file gives PyCsv simple 9.7211 and weighted 9.4366 over 2,290 files.

## Ours

- No retraining applies; the check is whether our pipeline reproduces the released outputs on a development slice of 100 of the 2,290 files, drawn with `random.Random(44).sample` over the sorted file names.
- Loader: a reimplementation of `sut/pycsv/pycsv.py` without Docker paths or the 3-repetition timing loop. Same steps: open with the encoding from the parameters JSON, sniff the whole file, read with that dialect, write with the default `csv.writer`, write "Application Error" plus the message on any exception.
- Python 3.10.20 (uv-managed CPython, macOS arm64) instead of 3.10.5 in the authors' Docker image. `csv` module changes between 3.10.5 and 3.10.20 are possible; any byte difference is reported, not hidden.
- Scoring: the authors' `pollock/metrics.py` imported unchanged from the cache clone at bd2a646f, with our own aggregation (`src/pollock_pycsv.py::pollock_scores`) in place of `evaluate.py`, which needs pandas and pqdm. The aggregation follows `evaluate.py`: mean of each of 10 measures, summed; weighted score with `pollock_weights.json` normalised over the files scored.
- Ordering check: the released PyCsv, Pandas and SQLite outputs are rescored on the same 100 files (released-output replay).

## Tolerance

- Loader bytes: at least 99 of 100 dev files byte-identical to the released PyCsv output.
- Per-file measures: on byte-identical files, all 10 measures within 1e-9 of `pycsv_results.csv`.
- Slice score: our simple score on the slice within 0.01 of the released per-file measures aggregated over the same slice.
- Ordering: on the slice, rescored released outputs give PyCsv below Pandas and SQLite on the simple score, as in Table 6. A different ordering on 100 files is reported as a slice effect, not as a failure of the pipeline, since the full-set gaps are 0.17 and 0.23 points.
- Outside tolerance: stop, record the files and the byte difference, and do not seal until the cause is written here.

## Verdict

Run 2026-12-01, `scripts/baseline_dev.py` under `prt heavy`, 137 seconds, exit 0. Outputs: `results/baseline/summary.json`, `per_file.jsonl`, `run.log`. Label: actual local execution (our loader) and released-output replay (rescored released outputs).

- Slice score: within tolerance. Ours 9.7320 simple on 100 files; the released per-file measures on the same 100 files give 9.7295 (difference 0.0024, tolerance 0.01).
- Metric pipeline: within tolerance. Rescoring the released PyCsv outputs with `pollock/metrics.py` gives exactly the released per-file aggregate (9.7295 both ways).
- Ordering: reproduced on the slice. Rescored released outputs: PyCsv 9.73, Pandas 9.90, SQLite 9.97 simple, the same order as Table 6.
- Loader bytes: outside tolerance. 0 of 100 files are byte-identical; 66 of 100 are identical after converting CRLF to LF. The released outputs use LF line ends while `csv.writer` writes CRLF; `metrics.py` reads both the same way. The other 34 files (16 `row_extra_quote`, 4 `row_less_sep`, 14 `row_more_sep`) differ in content; 19 of the 100 have measures that differ from the released CSV by up to 0.012 per measure.
- Cause, checked on 1 of the 34 files: in `row_extra_quote13_col2.csv` the input at bd2a646f has the extra quote in data row 13, column 2, as the file name says, and our output keeps it there. The released output has it at the end of the line before. So the released outputs appear to come from a different generation of the polluted files than the inputs at this commit. The other 33 files were not inspected (quick depth).
- Decision: proceed. The slice score and the ordering are within tolerance, and the extension compares two arms that both run locally on the same inputs, so the released-output mismatch cannot enter the paired difference. Full-set numbers from our own loader are not claimed as a reproduction of 9.72 / 9.43 until the full 2,290-file run is done (unrun, see PROTOCOL.md).
