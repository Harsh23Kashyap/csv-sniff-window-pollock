# UI Review

**Audited:** 2026-12-31
**Baseline:** `website/UI-SPEC.md`
**Screenshots:** refreshed at 1440px, 768px and 390px, with expanded disclosures, dark appearance and 200% tablet text

## Pillar scores

| Pillar | Score | Key finding |
|---|---:|---|
| Copywriting | 3/4 | The question, comparison and limits are clear. The result is repeated in the opening and in the study section. |
| Visuals | 4/4 | The opening pairs the interval result with an actual CSV example, then the inspector connects the study to individual files. |
| Color | 4/4 | The green-bar paper palette is restrained and follows the tokens in `website/src/site.css:1-9`. |
| Typography | 4/4 | Typewriter headings, book-style prose and monospaced file data each have a distinct job. |
| Spacing | 3/4 | The long one-page reading path fits the study format, though it takes several screens to reach the file inspector on a phone. |
| Experience design | 4/4 | Loading, retry, filtering, selection, comparison, export, playback and reduced-motion states are available. |

**Overall: 22/24**

## Priority fixes completed

1. Removed the stale process-credit sentence from the root README and replaced the old QA screenshots that displayed it.
2. Added website and repository links beside the project title in the README.
3. Corrected the evidence disclosure for the clean rerun and changed the data builder to compare the saved run files directly in a temporary report.
4. Added a project-path-safe SVG favicon. The final Lighthouse run found no browser-console errors.

## Detailed findings

### Copywriting (3/4)

The heading names the concrete question in `website/index.html:23-39`. The first screen states the denominator, result and control. The same central finding appears again in the study section at `website/index.html:55-74`. This gives readers a short entry point and a cited account below, at the cost of repetition.

### Visuals (4/4)

The first section has one quantitative focal point and one real file example. The interval figure is inline SVG with a text equivalent in `website/src/main.ts:150-176`. The inspector shows both dialects, excerpts and score measures for the selected file. The page uses the printout-paper idea consistently without decorative cards or stock imagery.

### Color (4/4)

`website/src/site.css:1-10` defines the sheet, text, accent, band and changed-score colors for light and dark appearance. The accent marks the interval, prefix window and primary actions. `qa/contrast.txt` records the palette contrast check.

### Typography (4/4)

`website/src/site.css:11-33` sets the body and heading hierarchy. Monospaced labels are reserved for file data and scores in `website/src/site.css:77-99`. Text scaling was checked at 200% on the tablet layout without horizontal overflow.

### Spacing (3/4)

Sections use the spacing and measure described by `website/UI-SPEC.md`, with a 68-character prose limit and clear section breaks. The full-page desktop capture is about 4,750 CSS pixels tall. The inspector follows the study narrative rather than a compact navigation rail, so phone readers scroll through the methods first.

### Experience design (4/4)

`website/index.html:17-20` provides a status and a recovery action. `website/index.html:81-99` groups the filters, file selector, finite playback, difference toggle and export. Local checks passed for four viewport widths, 200% text, changed and unchanged filters, file selection, playback, export validation, the hero shortcut, reduced motion and retry after a missing data file. The saved axe results report no WCAG 2.1 A/AA violations. A manual VoiceOver session was not run during this refresh.

## Files audited

- `README.md`
- `FINDINGS.md`
- `PUBLICATION_SCOPE.md`
- `website/index.html`
- `website/src/main.ts`
- `website/src/site.css`
- `website/build/project_data.py`
- `website/dist/`
- `qa/screenshots/`
- `qa/qa-report.json`
