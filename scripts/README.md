# scripts

- `baseline_dev.py`: the 100-file development slice baseline (seed 44) against the authors' released measures.
- `run_extension.py`: the sealed two-arm run over 2,190 files; takes an output folder (default `results/extension`).
- `extension_worker.py`: the per-file worker that `run_extension.py` calls.
- `secondary_groups.py`: per-group measures from `progress.jsonl`, run after the sealed run.
