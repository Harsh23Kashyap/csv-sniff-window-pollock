# Third-party notices

## Pollock benchmark (code and benchmark files)

- Source: https://github.com/HPI-Information-Systems/Pollock, commit bd2a646f4cf55d2bd4e76df511c9c9f675ae7bcc.
- License: MIT License, "Copyright (c) 20222 Gerardo Vitagliano" (year as written in the LICENSE file).
- Used here: `src/pollock_pycsv.py` reimplements the PyCsv loader and imports `pollock/metrics.py` from a local clone at run time. The site's file inspector shows short excerpts (up to 240 characters each) of benchmark files from `polluted_files/csv/`, built by `website/build/project_data.py`.

MIT License text: Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Pollock paper

- Vitagliano, Hameed, Jiang, Reisener, Wu, Naumann, "Pollock: A Data Loading Benchmark", PVLDB 16(8), 2023, https://www.vldb.org/pvldb/vol16/p1870-vitagliano.pdf, CC BY-NC-ND 4.0. Cited and described in our own words; no text or figures copied.

## Unslop

- Unslop by Damir Sokolovsky (https://x.com/heydamir), CC BY 4.0, commit 620163e. Its `SKILL.md` and `references/signs.md` were used as the checklist for the design review in `website/UNSLOP_REVIEW.md`. No Unslop text is copied into the site.

## Site build tools

- Vite and TypeScript (MIT and Apache-2.0), installed as dev dependencies in `website/package.json`; they are not shipped in `website/dist/`.
