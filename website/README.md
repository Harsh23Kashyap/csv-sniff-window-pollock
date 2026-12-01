# website

Static site built with Vite and TypeScript. `npm ci`, `npm run build` (writes `dist/`), `npm run check`, `npm run preview` (127.0.0.1). `SITE_BASE` sets the base path.

- `build/project_data.py`: builds `public/data.json` from `claims.json`, the run outputs and benchmark excerpts (needs the Pollock clone).
- `build/check_projection.py`: checks that the built data matches `claims.json` and the run summary.
- `tools/check_export.py`: accepts a case export only if it matches the bundled data exactly.
- `src/`, `index.html`, `404.html`: the page. Design notes in `UI-SPEC.md` and `UNSLOP_REVIEW.md`.
