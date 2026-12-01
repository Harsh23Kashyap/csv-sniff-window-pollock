# Substance

## What an expert learns

On Pollock, PyCsv's score barely depends on sniffing the whole file versus the first 1,024 characters (mean change -0.0117 points over 2,190 files, a tie by the sealed 0.02 margin), but every one of the 106 changed files gets worse, all of them through a changed dialect on structural pollution.

## Strongest objection

The weighted score gap (9.4349 to 9.3890, 0.0459 points) is more than twice the equivalence margin, which was set for the simple score only, so calling the result a tie depends on which Pollock score one treats as primary; and the released outputs do not match the inputs at this commit, so the full-set numbers are not a reproduction of Table 6.

## Auditor verdict

Accept (auditor, 2026-12-01). All 11 claims in claims.json trace to the run outputs and match the site text; the separate validator (16 of 16) and the clean rerun (4,380 of 4,380 rows, 0 differences) back C1 to C8. The finding is small (-0.0117 points, a tie by the sealed rule) but one-sided and explained by a single mechanism, so it is accepted as a narrow, honest result rather than parked as thin.
