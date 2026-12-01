# website/build

- `project_data.py`: writes `../public/data.json` from `claims.json`, the run outputs and benchmark excerpts; checks each benchmark file against `environment/inputs.sha256`. Needs the Pollock clone (`POLLOCK_REPO` or `../../cache/pollock/repo` from the package folder).
- `check_projection.py`: checks the built data against `claims.json` and the run summary (`npm run check`).
