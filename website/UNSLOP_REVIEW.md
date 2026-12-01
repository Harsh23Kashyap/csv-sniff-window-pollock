# Unslop review

Checklist: Unslop `SKILL.md` and `references/signs.md` by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images, 3 of 3 allowed: `qa/screenshots/desktop-home.png` (top 2,700 pixels), `qa/screenshots/tablet-text-200.png` and `qa/screenshots/phone-text-250.png` (each cut into side-by-side strips to fit one view).

## Signs checked and found absent

- Surfaces and color: one off-white sheet, no gradients on surfaces or text, no glows, one accent ink used for the window marker, the headline figure, the primary buttons and the interval. The only repeated tint is the green-bar band, which is the page's printout metaphor.
- Type: headings at weight 400, labels in sentence case with no tracking, one number format per context (four decimals for scores, thousands separators for counts), tabular figures in the measures table, no italic emphasis.
- Icons: none; no emoji.
- Copy: no greeting, no exclamation marks, no hype words; every change has its reference (whole file against the first 1,024 characters).
- Components: no pills or badges; one chart with one highlighted series; no stat-card row.
- Hero: a split of finding and one real file, one primary action; no centered stack, no social proof.
- Motion: only the user-started walk through the file list; no load animation; Play hidden under reduced motion.

## Signs found and fixed

- Dialect table showed the quote character as three quote marks in a row, which read as a rendering fault. Fixed: characters are named ("double quote (")", "comma (,)", "tab").
- The interval chart kept a minimum width in rem, so at 250% text it ran wider than the phone and the visible part showed only a slice of the band. Fixed: minimum width in pixels.
- Excerpt band stripes started inside the padding and drifted off the text lines. Fixed: band offset matches the padding.

## Left as is, with the reason

- The first screen repeats three claims that appear again in the study section. The first screen has to carry the finding and the control; the study section keeps every claim under its own setting heading.
- The phone 250% full-page capture repeats the page top more than once down its length. The page itself does not repeat (the DOM has one copy of each section, and the 200% tablet capture shows a single pass); this looks like the capture tool stitching a very tall page, and is noted rather than fixed.
- SVG tick labels on the chart do not grow with text size. The same values sit in the text line under the chart, which does grow.

## Enlarged text

- Tablet at 200%: every section reads in one column; tables keep 4 columns inside their scroll regions; no clipped text.
- Phone at 250%: one column, words hyphenate rather than overflow, the file name in the inspector wraps; QA overflow and narrow-column checks pass.

## QA runs

- Run 1: 37 passed, 4 failed (unbacked numbers from "1,024-character" tokenising, layout shift when the page loaded, phone 250% overflow from a long code path, narrow columns from rem padding). Report kept in `qa/history/`.
- Run 2 after fixes: 41 of 41 passed.
- Run 3 after the Unslop fixes: 41 of 41 passed, export checker exit 0.
