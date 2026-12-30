# Findings

Paper: Vitagliano et al., "Pollock: A Data Loading Benchmark", PVLDB 16(8), 2023. Code and data: HPI-Information-Systems/Pollock at commit bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc (MIT).

Question: does PyCsv's Pollock score depend on how much of the file `csv.Sniffer` sees? The paper sniffs the whole file. The Python 3.10 documentation example sniffs the first 1,024 characters.

## Primary result

Label: actual local execution, separately implemented local validation, clean rerun.

- Over 2,190 cohort files (all 2,290 files minus a 100-file development slice drawn with seed 44), the mean paired per-file score difference, 1,024-character window minus whole file, is -0.0117 points on a 0 to 10 scale. The 95% bootstrap interval is [-0.0138, -0.0096] (10,000 resamples, seed 44).
- Verdict by the rule sealed before the run: tie, because the interval lies inside the equivalence margin of plus or minus 0.02 points.
- The effect is small and one-sided, not absent. The interval excludes 0, and 106 of 2,190 files score differently between arms: 0 score higher with the 1,024-character window and 106 score lower.
- Mechanism check passed: 106 of 106 files with a nonzero difference also changed dialect. Dialect changed on 107 files; on the extra one (`file_quotation_char_0x27.csv`) the score did not change.

## Control beside it

The control is the whole-file arm, the paper's own PyCsv configuration, run in the same process on the same files and interpreter.

- Simple Pollock score over the 2,190 files: whole file 9.7238, 1,024-character window 9.7122.
- Weighted score (the authors' `pollock_weights.json`, normalised over cohort files): whole file 9.4349, 1,024-character window 9.3890. The weighted gap (0.0459) is larger than the simple gap and larger than the 0.02 margin; the margin was set for the simple primary endpoint only.

## Where the difference sits

- By file-name prefix, the 106 lower-scoring files are 90 `row_extra`, 14 `row_less` and 2 `file_field`.
- By the authors' pollution groups: only the structural group (806 files) moves, record F1 0.9241 to 0.9159 and cell F1 0.9880 to 0.9870. The table group (12 files) and the inconsistent group (728 files) are identical between arms.
- The authors' "inconsistent" group pattern begins with a literal "%", so `row_less` files fall in no group. This was copied unchanged from `evaluate.py`.
- Each arm returned "Application Error" on 1 file.

## Checks

- A separate validator (`validate/validate_extension.py`, using only the authors' `pollock.metrics`) passed 16 of 16 checks and rejected 4 of 4 planted corruptions (reordered files, a changed score, a changed cohort member, flipped arm labels). It rescored 414 of the 4,380 file-arm outputs from the converted files; the other checks cover every row. Record: `results/extension-validation.json`.
- A clean rerun from the same locked environment (CPython 3.10.20) into a new directory matched the first run on 4,380 of 4,380 rows, the summary and every converted file, with 0 differences (floats to 1e-12, everything else exact). The saved run is in `results/rerun-2/extension/`; `validate/compare_rerun.py` checks it against `results/extension/`.

## Baseline

Label: actual local execution and released-output replay, 100-file development slice.

- Our loader gives 9.7320 simple on the slice; the authors' released per-file measures give 9.7295 on the same 100 files (tolerance 0.01).
- Rescoring the released outputs on the slice reproduces the Table 6 order: PyCsv 9.73, Pandas 9.90, SQLite 9.97.

## What failed

- Byte match with the released PyCsv outputs failed its tolerance: 0 of 100 slice files are byte-identical, 66 of 100 after converting CRLF to LF. The other 34 differ in content. On the 1 of 34 inspected, the released output places an extra quote one line earlier than the input at this commit does, so the released outputs appear to come from a different generation of the polluted files. Both extension arms run on the same local inputs, so this cannot enter the paired difference.
- A first rerun attempt stopped at 1,716 of 4,380 lines when a network outage killed its agent. It is kept and not used.

## Limits

- One system (PyCsv), one window size (1,024 characters), one Python version (3.10.20, not the paper's 3.10.5).
- Files from the same pollution type share a generator; no clustering correction was applied.
- The full-set numbers are not a reproduction of Table 6's 9.72 / 9.43: the cohort excludes the 100 slice files, and the released outputs do not match the inputs at this commit byte for byte.

## Unrun

- A full 2,290-file reproduction of Table 6 with our loader: not run.
- Inspection of the other 33 of 34 slice files whose released output differs in content: not done.
- Other window sizes, an oracle-dialect ceiling, and a Python version comparison: proposed, not run.
