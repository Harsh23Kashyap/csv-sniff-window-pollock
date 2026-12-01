# Sources

All accessed 2026-12-01.

| Source | URL | Version or commit | License | Used for |
| --- | --- | --- | --- | --- |
| Eugene Wu homepage | https://www.cs.columbia.edu/~ewu/ | page as served 2026-12-01 | not stated | title, email, applicant instructions, publication list |
| DAPLab page | https://dap.cs.columbia.edu | page as served 2026-12-01 | not stated | M.S. recruiting status, lab contact |
| Pollock paper (Vitagliano, Hameed, Jiang, Reisener, Wu, Naumann) | https://www.vldb.org/pvldb/vol16/p1870-vitagliano.pdf | PVLDB 16(8):1870-1882, 2023, DOI 10.14778/3594512.3594518; PDF sha256 7c4c3e4517a5934d918d51e51f127067c60769ee9d6746166053d00a31a68321 | CC BY-NC-ND 4.0 | method, metric definitions, Tables 5 to 7, stated limits |
| Pollock repository | https://github.com/HPI-Information-Systems/Pollock | commit bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc | MIT (LICENSE file read) | PyCsv loader script, evaluation and metric code, 2,290 benchmark files with clean versions and parameters, released loader outputs |
| Python 3.10 csv documentation | https://docs.python.org/3.10/library/csv.html | page as served 2026-12-01 | not checked | Sniffer example with a 1,024-byte sample (extension arm) |
| CleverCSV paper (van den Burg, Nazábal, Sutton) | not fetched; cited from reference [35] of the Pollock paper | Data Mining and Knowledge Discovery 33(6):1799-1820, 2019 | not checked | closest prior work named in IDEAS.md |
| uv-managed CPython | https://github.com/astral-sh/python-build-standalone | 3.10.20 | not checked | interpreter for baseline and extension |

Local copies sit in the shared cache at `cache/pollock/` (paper PDF and a depth-1 clone, 2.5 GB, most of it `results/`). No repository file is copied into this package. `src/pollock_pycsv.py` reimplements `sut/pycsv/pycsv.py` and imports `pollock/metrics.py` from the cache clone at run time; its header carries the MIT attribution.
