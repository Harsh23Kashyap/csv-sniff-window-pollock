# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root.

## C1

Over 2,190 files, sniffing only the first 1,024 characters changes PyCsv's mean per-file Pollock score by -0.0117 points (95% interval -0.0138 to -0.0096) against sniffing the whole file.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/mean_diff, results/extension/summary.json#/primary/ci95, results/extension/summary.json#/primary/n_files
- Display values: 2,190, 1,024, -0.0117, 95%, -0.0138, -0.0096

## C2

By the rule sealed before the run, this is a tie: the interval lies inside the plus or minus 0.02 point margin.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/verdict, PROTOCOL.md
- Display values: 0.02

## C3

The effect is small and one-sided: 106 of 2,190 files score differently, all 106 lower with the 1,024-character window and 0 higher.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/discordant, results/extension/summary.json#/primary/treatment_worse, results/extension/summary.json#/primary/treatment_better
- Display values: 106, 2,190, 1,024, 0

## C4

All 106 files whose score changed also changed detected dialect; dialect changed on 107 files.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/mechanism_nonzero_with_dialect_change, results/extension/summary.json#/dialect_changed_files
- Display values: 106, 107

## C5

Simple Pollock score: whole file 9.7238, 1,024-character window 9.7122; weighted: 9.4349 and 9.3890.

- Label: actual local execution
- Evidence: results/extension/summary.json#/arms/full/simple, results/extension/summary.json#/arms/prefix1024/simple, results/extension/summary.json#/arms/full/weighted, results/extension/summary.json#/arms/prefix1024/weighted
- Display values: 9.7238, 1,024, 9.7122, 9.4349, 9.3890

## C6

Only the structural group (806 files) moves: record F1 0.9241 to 0.9159, cell F1 0.9880 to 0.9870.

- Label: actual local execution
- Evidence: results/extension-groups.json#/groups/structural
- Display values: 806, 0.9241, 0.9159, 0.9880, 0.9870

## C7

A separate validator passed 16 of 16 checks and rejected 4 of 4 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 16, 4

## C8

A clean rerun matched the first run on 4,380 of 4,380 rows with 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json#/rows_compared, results/rerun.json#/differences
- Display values: 4,380, 0

## C9

On a 100-file slice our loader scores 9.7320 against 9.7295 from the authors' released measures, and rescored released outputs keep the paper's order: PyCsv 9.73, Pandas 9.90, SQLite 9.97.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline/summary.json
- Display values: 100, 9.7320, 9.7295, 9.73, 9.90, 9.97

## C10

0 of 100 slice outputs match the released PyCsv outputs byte for byte, 66 of 100 after normalising line ends.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline/summary.json
- Display values: 0, 100, 66

## C11

Not run: a full 2,290-file reproduction of Table 6 with our loader, and other window sizes.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 2,290, 6
