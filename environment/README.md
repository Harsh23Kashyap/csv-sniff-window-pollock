# Environment

Fresh machine setup, from the package folder:

1. Install uv (https://docs.astral.sh/uv/) and let it fetch CPython 3.10: `uv python install 3.10`.
2. Clone the benchmark at the pinned commit into the shared cache, two levels up from the package:
   ```
   git clone https://github.com/HPI-Information-Systems/Pollock ../../cache/pollock/repo
   git -C ../../cache/pollock/repo checkout bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc
   ```
   Or set `POLLOCK_REPO` to another clone. Git LFS is not needed.
3. Check the inputs: `cd ../../cache/pollock/repo && shasum -a 256 -c ../../../projects/<package>/environment/inputs.sha256`, with the package folder name in place of `<package>`.
4. Create the environment: `cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.10`.
5. Tests: `environment/.venv/bin/python -m pytest -q tests`.

Files: `pyproject.toml` (direct pins), `uv.lock` (full lock), `inputs.sha256` (benchmark inputs and the authors' metric code).
