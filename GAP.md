# Gap: Pollock and PyCsv dialect sniffing

## Demonstrated

Vitagliano et al. (PVLDB 16(8), 2023) generate 2,289 CSV files from one 84-line source, each breaking one rule of the RFC 4180 grammar once, and score 16 loaders on success plus header, record and cell precision, recall and F1. PyCsv, Python 3.10.5 `csv` with `csv.Sniffer` run on the whole file, scores 9.72 simple and 9.43 weighted out of 10 (Table 6). Assumptions: one pollution per file, a "best effort" configuration chosen by the authors per loader, and one source table whose shape is the median of a 3,712-file survey.

## Reproducible here

Everything for PyCsv runs on this laptop with the standard library plus the authors' MIT-licensed metric code. On a 100-file development slice our loader scores 9.7320 against 9.7295 from the released per-file measures, and the released outputs give the paper's ordering PyCsv < Pandas < SQLite (BASELINE_FIDELITY.md). The full 2,290-file run is estimated at about 13 minutes per arm (0.34 s per file, measured on the slice), not yet run.

## Weakness

The PyCsv configuration hands `csv.Sniffer` the entire file. The Python documentation's Sniffer example (https://docs.python.org/3.10/library/csv.html, read 2026-12-01) passes only a prefix, `csv.Sniffer().sniff(csvfile.read(1024))`. The benchmark therefore measures a configuration that differs from the documented usage, and the paper does not say how much of PyCsv's score depends on that choice. Row-level pollutions (1,428 of 2,289 files change the delimiter count of one row; 850 change a structural character, many in one row) sit at every row position, so a 1,024-byte window (the header plus about 3 data rows of 84 lines) sees the polluted row in only a few files and the clean rows in the rest. Which way that moves the score is not obvious from the paper.

## Prior work

The paper itself varies loader versions and configurations across systems, not the sniffer's sample size within one system (Sections 4 and 4.4). CleverCSV (van den Burg, Nazábal and Sutton, Data Mining and Knowledge Discovery 33(6), 2019, reference [35] of the Pollock paper) is the dialect detector the paper also benchmarks, and it is the closest work met in the reading; it compares against `csv.Sniffer` but on its own corpus, not on Pollock. No literature search was run at quick depth.

## Outcomes

- Useful: the paired per-file difference between the 1,024-byte prefix and whole-file sniff has a 95% bootstrap interval excluding zero with at least 10 discordant files, in either direction, and the mechanism check holds (every nonzero difference comes with a changed dialect).
- Tie: the 95% interval lies inside plus or minus 0.02 points, which says PyCsv's Table 6 score does not depend on the sniff window.
- Failure: the mechanism check fails (a score difference without a dialect change), which would mean the loader is not deterministic given the dialect, or the run breaks the seal.
