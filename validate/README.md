# validate

Written separately from `src/` and `scripts/` and imports nothing from them.

- `validate_extension.py`: recomputes file scores, the paired mean, interval and mechanism count from raw outputs, using only the authors' `pollock/metrics.py`; also plants 4 corruptions and checks each is rejected. Usage: `validate_extension.py [run_dir] [out_json]`. It reads the clone at `../../cache/pollock/repo` only (no `POLLOCK_REPO` override).
- `compare_rerun.py`: compares a rerun folder with the first run (floats to 1e-12, the rest exact). Usage: `compare_rerun.py <orig> <new> [out_json]`; it refuses to overwrite an existing output.
