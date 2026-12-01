# UI spec: how much of a CSV file does PyCsv's sniffer need to see?

## Audience and job

A database researcher who knows the Pollock benchmark, or a reader who does not. In one visit they should learn what Pollock measures, how close our loader came to the paper on a 100-file slice, what changed when `csv.Sniffer` saw only the first 1,024 characters, and be able to open one real polluted file, see where the sniffing evidence sits relative to that window, compare the two arms and export the case.

## Visual direction from the research object

The object is a polluted CSV file read by a sniffer that looks at a prefix. The page borrows from continuous-form green-bar printout paper, the medium CSV dumps were once read on: a warm off-white sheet, faint green bands behind file excerpts, a monospaced excerpt face and a typewriter heading face. The accent is the ink green of the bands, used for the window marker, the primary action and the one interval on the chart. No gradients, glows or cards in a row.

## Type pairing

- Headings: American Typewriter, then Courier New, then serif. Weight 400 and 500 only.
- Text: Iowan Old Style, then Georgia, then serif, 1.0625rem, line height 1.55.
- File excerpts, dialect fields and per-file numbers: Courier New, tabular figures.

## Palette with contrast (declared in palette.json, checked by `prt contrast`)

| Role | Light | Dark |
|---|---|---|
| Sheet (bg) | #fbfaf6 | #14170f |
| Text | #1d1f1a | #e8e6dc |
| Muted text | #4d5247 | #b4b8a8 |
| Accent ink | #19663f | #7fd0a2 |
| Band (excerpt rows) | #e7f1e8 | #1d2a20 |
| Hairline (UI lines) | #7d8475 | #6f7865 |
| Worse marker | #8a3b12 | #f0a57a |

Text pairs pass 4.5:1, UI lines pass 3:1 against the sheet and the band.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48. Measure for prose capped at 68ch. Sections separated by a hairline and 48px.

## Layout archetype

One long printout sheet. First screen: question, finding with its denominator, the control beside it, one saved example (a real file with its ruler) and one action (open that file in the inspector). Then two halves with their own headings: "The paper" and "Our study", then the file inspector, then disclosures for methods and limits, evidence, sources and licenses.

## Signature visualisation

The character ruler: one horizontal bar for a whole file, the first 1,024 characters shaded in accent ink, and a tick where the file's first doubled quote sits. Under it, two excerpts on green-bar bands: the last characters inside the window and the line holding the first doubled quote. This is drawn from the real file bytes at build time.

## Measured chart

One chart only: the paired 95% interval for the mean per-file difference against the sealed tie margin of plus or minus 0.02 points and the zero line. Inline SVG, values from claims C1 and C2, with a text equivalent.

## Application view

One inspector. Select one of the 107 files whose detected dialect changed (filter: score changed or not). It shows both arms' dialect fields, the ruler and excerpts, the 10 Pollock measures per arm side by side with the per-file difference, and an Export button that downloads a case JSON with package version, data sha256 and claim ids. `tools/check_export.py` recomputes the difference from the measures and compares the case with `data.json`. A user-started, finite walk through the changed files (Play, Pause) stops on hidden tabs and is replaced by the static list under reduced motion.

## Control states

Buttons and select at least 44px; hover darkens the sheet behind by one step; focus is a 3px accent outline with 2px offset; pressed buttons carry `aria-pressed`; disabled is never used to hide an action.

## Motion

Only the walk-through. No load animation. Reduced motion hides Play.

## Copy tone

Plain and specific. Numbers carry denominators. Headline numbers come from claims.json; per-file values in the inspector are projected from the validated `progress.jsonl` and checked by `build/check_projection.py`. Each claim sits under a heading that names its setting (slice, whole file, first 1,024 characters).

## References and the decision each informed

1. Green-bar continuous-form computer paper: the band colour and the sheet as the page surface.
2. Python `csv.Sniffer` documentation example that reads 1,024 characters: the ruler's window length and the inspector's comparison.
3. The Pollock paper's per-file measure list: the 10-row measures table in the inspector.
4. Unslop signs (Damir Sokolovsky, CC BY 4.0): no uppercase tracked labels, one accent, one chart, quiet numbers.
