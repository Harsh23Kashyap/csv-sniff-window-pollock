# Data and licenses

| Item | Source | License | How it is used here |
|---|---|---|---|
| Pollock code and benchmark files (2,289 polluted CSV files plus 1 clean source file, released loader outputs, `pollock/metrics.py`, `pollock_weights.json`) | https://github.com/HPI-Information-Systems/Pollock, commit bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc | MIT, copyright Gerardo Vitagliano | Cloned outside the package and read at run time; pinned by `environment/inputs.sha256` (6,876 hashes). Not copied into the repository except short excerpts (up to 240 characters per file) in the site data. |
| Converted outputs in `results/` | Produced by our runs on the files above | Derived from MIT-licensed inputs; the Pollock MIT notice applies | Evidence for every claim |
| Pollock paper, PVLDB 16(8), 2023 | https://www.vldb.org/pvldb/vol16/p1870-vitagliano.pdf | CC BY-NC-ND 4.0 | Cited and described in our own words; no text or figures copied; the PDF is not redistributed |
| Python packages in `environment/uv.lock` | PyPI | Each package's own license | Installed locally, not redistributed |
| Vite and TypeScript | npm | MIT and Apache-2.0 | Build tools only; not shipped in `website/dist/` |
| Our code, tests, validators and site | This project | MIT (`LICENSE`) | |

No personal data, credentials or private datasets are used.
