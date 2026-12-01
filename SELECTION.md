# Paper selection: Eugene Wu, Columbia

Checked: 2026-12-01. Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. No pre-screen file exists at `tracker/eligibility/eugene-wu-columbia.json` on 2026-12-01, so nothing was inherited. Candidates come from the publication list on https://www.cs.columbia.edu/~ewu/. He did not name or offer a paper.

## Candidate 1: Pollock: A Data Loading Benchmark

- Venue and year: PVLDB 16(8), 1870 to 1882, 2023. DOI 10.14778/3594512.3594518.
- Authors: Gerardo Vitagliano, Mazhar Hameed, Lan Jiang, Lucas Reisener (Hasso Plattner Institute, University of Potsdam), Eugene Wu (Columbia University), Felix Naumann (Hasso Plattner Institute). Wu is author 5 of 6; the paper's author block gives his affiliation as Columbia University and a Columbia email address. The homepage lists the paper in its Aug 2023 news item.
- Open-access URL: https://www.vldb.org/pvldb/vol16/p1870-vitagliano.pdf (paper license CC BY-NC-ND 4.0, stated on page 1).
- Code: https://github.com/HPI-Information-Systems/Pollock, commit bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc. LICENSE file read: MIT License, "Copyright (c) 20222 Gerardo Vitagliano" (the year typo is in the file).
- Data: the 2,290 benchmark files (1 source file plus 2,289 polluted files, with clean ground truth and loading parameters) ship in the same repository under the MIT license. The released loader outputs of every system are also in `results/`.
- Claim to reproduce: a result-quality claim, not a timing claim. Table 6 gives each system's Pollock score (sum of 10 measures, max 10) over the 2,289 + 1 files. For PyCsv 3.10.5 (Python's standard `csv` module): simple 9.72, weighted 9.43. Pandas 1.4.3: 9.89 and 9.43. SQLite 3.39.0: 9.95 and 9.37.

Feasibility gate:
- Authorship: pass (Columbia affiliation printed on the paper).
- Access: pass (open PDF on vldb.org).
- Artifact: pass. The loader for PyCsv is `sut/pycsv/pycsv.py` (57 lines, standard library only); scoring is `evaluate.py` (152 lines) and `pollock/metrics.py` (114 lines). Pip-only requirements (pandas, chardet, multiset, joblib, pqdm, dateparser, python-dotenv and others in `requirements.txt`). The repo's own runner uses Docker; we skip Docker and call the Python scripts directly with paths changed, which needs no compiled toolchain.
- Data: pass. Public, in-repo, MIT; no Git LFS needed for `polluted_files/` (files checked present: 2,290 csv, 2,290 clean, 2,290 parameters). Only `survey/csv/` is in LFS and is not needed for Table 6.
- Compute fit: pass, estimated. Each file is 84 rows by 9 columns; loading 2,290 small files with the `csv` module and scoring them is CPU work on the order of minutes on a laptop. Not yet run; the estimate is unrun until stage execution.
- Scale: pass. The full benchmark runs at its original scale, so no reduction is needed for the effect to show.
- Cautions: `requirements.txt` pins pandas 1.2.2 and scipy 1.5.4, which predate the local Python 3.14.6; newer pins will be needed and recorded. The paper's Python was 3.10.5, so the `csv` module's behaviour may differ slightly; that is itself measurable. The repo clone is 2.5 GB because of `results/` (kept in the shared cache, not in the package).

Substance scores (judgement, out of 100):
- Scientific value (30): 21. A formal pollution model plus a scored benchmark; the scores give a concrete, checkable number per system.
- Centrality to Wu (25): 13. He is a co-author, not first or last author; the work sits in his data systems line, while his current homepage focus is data systems for AI agents.
- Headroom (20): 15. The paper's own stated limit is single-pollution files only (Section 6); multi-pollution files and newer loader versions are open.
- Scale invariance (15): 15. Runs at full scale.
- Application and fit (10): 8. CSV loading robustness matters for any agent or pipeline that ingests raw files, which links to his DAPLab focus.
- Total: 72 of 100.

## Candidate 2: Be CARE-ful with Text-to-SQL Benchmarks (shortlisted, not assessed)

- Listed on the homepage as: Haonan Wang, Jerry Liu, Elaine Ang, Reya Vir, Tianle Zhou, Mihir Agarwal, Hongyuan Kang, Yusen Zhang, Eugene Wu; Preprint 2026.
- Not assessed: candidate 1 passed the gate first, so under the speed-first rule no time was spent on this one. Its authorship, code, license and compute fit were not checked.

## Chosen paper

Winner: Pollock: A Data Loading Benchmark (PVLDB 16(8), 2023). It is chosen because it passed every gate item first, its primary result is a correctness score rather than wall-clock timing, the loader under test is Python's standard library, and the data and code are public under MIT. The reproduction target is the PyCsv row of Table 6 (simple 9.72, weighted 9.43 over 2,289 + 1 files); the loading-time column of Table 6 is out of scope.
