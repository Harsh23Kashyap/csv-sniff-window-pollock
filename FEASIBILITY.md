# Feasibility

Checked 2026-12-01 on macOS 26 (Darwin 25.6.0), Apple silicon.

## Tools

- uv 0.11.31 (Homebrew).
- CPython 3.10.20, uv-managed (`~/.local/share/uv/python/cpython-3.10-macos-aarch64-none`). The paper used 3.10.5 in Docker on Linux.
- Python packages, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (sha256 14d677dd...d3c8): chardet 4.0.0, multiset 3.0.1, price-parser 0.3.4 (the paper's pins), python-dateutil 2.9.0.post0, joblib 1.4.2, numpy 1.26.4, pytest 8.3.4. Pandas, scipy, pqdm and clevercsv from the authors' `requirements.txt` are not needed: our aggregation replaces `evaluate.py`.

## Install commands used

```
cd projects/study-044/environment
uv lock --python 3.10
UV_PROJECT_ENVIRONMENT=.venv uv sync --python 3.10
```

## Pinned inputs

- Pollock repository at bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc, depth-1 clone in `cache/pollock/repo`.
- `environment/inputs.sha256` lists 6,876 sha256 hashes: the 2,290 polluted csv files, their 2,290 clean versions and 2,290 parameter files, plus `pollock/metrics.py` (e9d7d08b...efc9), `pollock/data_types.py`, `pollock/timeparser.py`, `pollock_weights.json` (94d0f558...0788), `sut/pycsv/pycsv.py` (c7b7f629...0313) and the released `pycsv_results.csv`.
- `pollock/timeparser.py` runs `date +%x` through `subprocess` once to read the locale's date format; read before running, no other process calls.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 7 passed in 2.17 s.
- Baseline on 100 dev files: 137 s for 400 scorings (our output plus 3 released systems), about 0.34 s per file per arm. The sealed run is 2,190 files by 2 arms, estimated 25 minutes, under `prt heavy`.
- Disk: package outputs for the sealed run are 4,380 converted files of about 22 KB, about 96 MB.
