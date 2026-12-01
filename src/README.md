# src

- `pollock_pycsv.py`: the PyCsv loader from Pollock, reimplemented with the sniff window as a parameter (whole file or first N characters). Reads benchmark files from `POLLOCK_REPO` (default `../../cache/pollock/repo`).
- `analysis.py`: paired differences, bootstrap interval and the sealed tie rule.

Both files are sealed in `results/freeze.json`.
