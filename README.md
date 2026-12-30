# CSV sniff window and PyCsv's score on the Pollock benchmark

Published explorer: [website](https://harsh23kashyap.github.io/csv-sniff-window-pollock/)

Source code and saved evidence: [GitHub repository](https://github.com/Harsh23Kashyap/csv-sniff-window-pollock)

This project reruns one loader from the Pollock data-loading benchmark (Vitagliano, Hameed, Jiang, Reisener, Wu, Naumann, "Pollock: A Data Loading Benchmark", PVLDB 16(8), 2023; code and data at https://github.com/HPI-Information-Systems/Pollock, commit bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc) and tests one setting the paper fixes.

## Question

Pollock's PyCsv loader passes the whole file to Python's `csv.Sniffer` to detect the dialect. The Python 3.10 documentation example passes the first 1,024 characters. Does that choice change PyCsv's Pollock score?

## Finding

- Over 2,190 files, the 1,024-character window changes the mean per-file score by -0.0117 points (0 to 10 scale), 95% bootstrap interval -0.0138 to -0.0096. By the rule sealed before the run, this is a tie: the interval lies inside plus or minus 0.02 points.
- The change is small and always a loss: 106 of 2,190 files score differently, all 106 lower and 0 higher. All 106 also changed detected dialect (107 files changed dialect in total).
- Control, the paper's whole-file setting on the same files: simple score 9.7238 against 9.7122 with the window; weighted 9.4349 against 9.3890.
- Main limit: the weighted gap (0.0459) is larger than the 0.02 margin, which was set for the simple score only.

Full write-up: `FINDINGS.md`. Every number has a claim id in `CLAIMS.md` and `claims.json`.

## What was reproduced, extended and built

- Reproduced (100-file development slice): our loader scores 9.7320 against 9.7295 from the authors' released per-file measures, and rescored released outputs keep the paper's order, PyCsv 9.73, Pandas 9.90, SQLite 9.97. The byte check failed: 0 of 100 outputs match the released ones exactly, 66 of 100 after normalising line ends. A full 2,290-file reproduction of Table 6 was not run.
- Extended and measured: the two-arm sniff-window comparison above, sealed in `PROTOCOL.md` and `results/freeze.json` before it ran.
- Checked: a separate validator (`validate/`) passed 16 of 16 checks and rejected 4 of 4 planted corruptions; a clean rerun matched 4,380 of 4,380 rows with 0 differences.
- Application: a static site (`website/`) with the result, one interval chart and a file inspector for the 107 files whose dialect changed, with an export of any case and a checker for exports.

## Install

From this folder, with uv installed:

```
uv python install 3.10
git clone https://github.com/HPI-Information-Systems/Pollock ../../cache/pollock/repo
git -C ../../cache/pollock/repo checkout bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc
cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.10 && cd ..
```

Set `POLLOCK_REPO` to use a clone elsewhere. `environment/README.md` has the input hash check.

## Run

- Tests: `environment/.venv/bin/python -m pytest -q tests`
- Extension (both arms, about 18 minutes here): `environment/.venv/bin/python scripts/run_extension.py "$(mktemp -d)/extension"`
- Validator on the saved run: `environment/.venv/bin/python validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"`
- Rerun comparison: `python3 validate/compare_rerun.py results/extension results/rerun-2/extension "$(mktemp -d)/rerun.json"`

## Site

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`). The preview binds 127.0.0.1.

## Evidence labels

`actual local execution` (ran here), `released-output replay` (rescored the authors' released outputs), `separately implemented local validation`, `clean rerun`, `locally QA checked`, `unrun`. Each claim carries one in `claims.json`.

## Limits

- One system (PyCsv), one window size (1,024 characters), Python 3.10.20 rather than the paper's 3.10.5.
- Files from one pollution type share a generator; no clustering correction was applied.
- The full-set numbers are not a reproduction of Table 6: the cohort excludes the 100 slice files, and the released outputs do not match the inputs at this commit byte for byte.

## Licenses and credits

Our code is MIT (`LICENSE`). Pollock code and benchmark files are MIT, copyright Gerardo Vitagliano; the paper is CC BY-NC-ND 4.0 and is described here in our own words. Details in `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

## Affiliation

This project is independent and is not affiliated with or endorsed by the Pollock authors, the Hasso Plattner Institute or Columbia University.
