import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Arm { dialect: Record<string, string | boolean | null> | null; measures: Record<string, number>; score: number }
interface Case {
  file: string; group: string; length: number; first_doubled_quote: number;
  window_tail: string; dq_context: string; dq_context_start: number;
  arms: { full: Arm; prefix1024: Arm }; score_diff: number;
}
type Data = StudyData & { window: number; measures: string[]; cases: Case[] };

const PREFS_KEY = "study-044-inspector";
const EXAMPLE = "row_extra_quote10_col7.csv";
const MEASURE_LABEL: Record<string, string> = {
  success: "Loaded without error", header_precision: "Header precision", header_recall: "Header recall", header_f1: "Header F1",
  record_precision: "Record precision", record_recall: "Record recall", record_f1: "Record F1",
  cell_precision: "Cell precision", cell_recall: "Cell recall", cell_f1: "Cell F1",
};
const FIELD_LABEL: Record<string, string> = {
  delimiter: "Delimiter", quotechar: "Quote character", doublequote: "Doubled quote means a literal quote",
  escapechar: "Escape character", skipinitialspace: "Skip space after delimiter",
};
const CHAR_NAME: Record<string, string> = { ",": "comma (,)", ";": "semicolon (;)", "\t": "tab", "|": "pipe (|)", " ": "space", "\"": "double quote (\")", "'": "single quote (')" };
const EVIDENCE: Record<string, string> = {
  C1: "results/extension/summary.json (primary)", C2: "results/extension/summary.json (verdict) and PROTOCOL.md",
  C3: "results/extension/summary.json (discordant files)", C4: "results/extension/summary.json (mechanism check)",
  C5: "results/extension/summary.json (arms)", C6: "results/extension-groups.json", C7: "results/extension-validation.json",
  C8: "results/rerun-2/extension/ and validate/compare_rerun.py", C9: "BASELINE_FIDELITY.md and results/baseline/summary.json",
  C10: "BASELINE_FIDELITY.md and results/baseline/summary.json", C11: "PROTOCOL.md",
};

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const footer = document.querySelector<HTMLElement>("#footer")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const SVG = "http://www.w3.org/2000/svg";

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}
const fmt = (x: number, d = 4) => x.toFixed(d);
const signed = (x: number, d = 4) => (Math.abs(x) < 1e-12 ? "0" : (x > 0 ? "+" : "") + x.toFixed(d));
const chars = (n: number) => n.toLocaleString("en-US");
const show = (s: string) => s.replace(/\t/g, "⇥").replace(/\r?\n/g, "↵\n");

function claim(data: Data, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c.text;
}

function ruler(c: Case, win: number): HTMLElement {
  const wrap = el("div", undefined, "ruler");
  const s = svg("svg", { viewBox: "0 0 1000 40", preserveAspectRatio: "none", role: "img",
    "aria-label": c.first_doubled_quote >= 0
      ? `File of ${chars(c.length)} characters; the window covers the first ${chars(win)}; the first doubled quote is at character ${chars(c.first_doubled_quote)}, ${c.first_doubled_quote < win ? "inside" : "outside"} the window`
      : `File of ${chars(c.length)} characters; the window covers the first ${chars(win)}; the file has no doubled quote` });
  const x = (n: number) => (n / c.length) * 1000;
  s.append(svg("rect", { x: 0, y: 14, width: 1000, height: 12, class: "r-file" }));
  s.append(svg("rect", { x: 0, y: 8, width: x(win), height: 24, class: "r-window" }));
  if (c.first_doubled_quote >= 0) s.append(svg("rect", { x: x(c.first_doubled_quote) - 2, y: 2, width: 4, height: 36, class: "r-dq" }));
  wrap.append(s);
  const legend = el("p", undefined, "ruler-legend");
  legend.append(el("span", `Shaded: first ${chars(win)} characters`, "k-window"), " ");
  legend.append(el("span", c.first_doubled_quote >= 0 ? `Tick: first doubled quote, character ${chars(c.first_doubled_quote)} of ${chars(c.length)}` : `No doubled quote in ${chars(c.length)} characters`, "k-dq"));
  wrap.append(legend);
  return wrap;
}

function excerpt(title: string, text: string, mark?: number): HTMLElement {
  const fig = el("figure", undefined, "excerpt");
  fig.append(el("figcaption", title));
  const region = el("div", undefined, "scroll-region");
  region.setAttribute("role", "region");
  region.setAttribute("aria-label", title);
  region.tabIndex = 0;
  const pre = el("pre");
  if (mark !== undefined && mark >= 0) {
    pre.append(show(text.slice(0, mark)));
    pre.append(el("mark", show(text.slice(mark, mark + 2))));
    pre.append(show(text.slice(mark + 2)));
  } else pre.textContent = show(text);
  region.append(pre);
  fig.append(region);
  return fig;
}

function dialectTable(c: Case): HTMLElement {
  const region = el("div", undefined, "scroll-region");
  region.setAttribute("role", "region");
  region.setAttribute("aria-label", "Detected dialect by arm");
  region.tabIndex = 0;
  const t = el("table");
  t.append(el("caption", "Detected dialect"));
  const head = el("tr");
  ["Field", "Whole file", "First 1,024 characters"].forEach((h) => { const th = el("th", h); th.scope = "col"; head.append(th); });
  t.appendChild(el("thead")).append(head);
  const body = t.appendChild(el("tbody"));
  for (const f of Object.keys(FIELD_LABEL)) {
    const a = c.arms.full.dialect?.[f], b = c.arms.prefix1024.dialect?.[f];
    const tr = el("tr");
    const th = el("th", FIELD_LABEL[f]); th.scope = "row"; tr.append(th);
    const v = (x: unknown) => (x === null || x === undefined ? "none" : x === true ? "yes" : x === false ? "no" : CHAR_NAME[String(x)] ?? String(x));
    tr.append(el("td", v(a)), el("td", v(b), a !== b ? "changed" : undefined));
    if (a !== b) tr.className = "row-changed";
    body.append(tr);
  }
  region.append(t);
  return region;
}

function measuresTable(c: Case, data: Data, onlyDiff: boolean): HTMLElement {
  const region = el("div", undefined, "scroll-region");
  region.setAttribute("role", "region");
  region.setAttribute("aria-label", "Pollock measures by arm");
  region.tabIndex = 0;
  const t = el("table", undefined, "num");
  t.append(el("caption", "Pollock measures for this file"));
  const head = el("tr");
  ["Measure", "Whole file", "First 1,024 characters", "Change"].forEach((h) => { const th = el("th", h); th.scope = "col"; head.append(th); });
  t.appendChild(el("thead")).append(head);
  const body = t.appendChild(el("tbody"));
  for (const m of data.measures) {
    const a = c.arms.full.measures[m], b = c.arms.prefix1024.measures[m];
    if (onlyDiff && Math.abs(b - a) < 1e-12) continue;
    const tr = el("tr");
    const th = el("th", MEASURE_LABEL[m]); th.scope = "row"; tr.append(th);
    tr.append(el("td", fmt(a)), el("td", fmt(b)), el("td", signed(b - a), b < a ? "worse" : undefined));
    body.append(tr);
  }
  const tr = el("tr", undefined, "total");
  const th = el("th", "File score, out of ten"); th.scope = "row"; tr.append(th);
  tr.append(el("td", fmt(c.arms.full.score)), el("td", fmt(c.arms.prefix1024.score)), el("td", signed(c.score_diff), c.score_diff < 0 ? "worse" : undefined));
  t.appendChild(el("tfoot")).append(tr);
  region.append(t);
  return region;
}

const compactInterval = matchMedia("(max-width: 760px)");

function chart(data: Data): void {
  // Values come from claim C1 (mean and interval) and C2 (margin); the claim text is parsed so the chart cannot drift from it.
  const c1 = data.claims.find((x) => x.id === "C1")!.display_values;
  const margin = Number(data.claims.find((x) => x.id === "C2")!.display_values[0]);
  const mean = Number(c1[2]), lo = Number(c1[4]), hi = Number(c1[5]);
  const compact = compactInterval.matches;
  const W = compact ? 250 : 640;
  const H = 120, pad = compact ? 20 : 40, span = 0.03;
  const x = (v: number) => pad + ((v + span) / (2 * span)) * (W - 2 * pad);
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", class: compact ? "interval compact-interval" : "interval",
    "aria-label": `Mean change ${c1[2]} points, 95% interval ${c1[4]} to ${c1[5]}, inside the tie margin of minus to plus ${margin}` });
  s.append(svg("rect", { x: x(-margin), y: 20, width: x(margin) - x(-margin), height: 60, class: "c-margin" }));
  s.append(svg("line", { x1: x(0), x2: x(0), y1: 14, y2: 86, class: "c-zero" }));
  s.append(svg("line", { x1: x(lo), x2: x(hi), y1: 50, y2: 50, class: "c-ci" }));
  s.append(svg("circle", { cx: x(mean), cy: 50, r: 6, class: "c-mean" }));
  for (const [v, label] of [[-margin, `-${margin}`], [0, "0"], [margin, `+${margin}`]] as [number, string][]) {
    const t = svg("text", { x: x(v), y: 106, "text-anchor": "middle", class: "c-tick" });
    t.textContent = label;
    s.append(t);
  }
  const region = el("div", undefined, "scroll-region");
  region.setAttribute("role", "region");
  region.setAttribute("aria-label", "Interval chart");
  region.tabIndex = 0;
  region.append(s);
  $("#chart").replaceChildren(region);
  $("#chart-text").textContent = `Dot: mean change ${c1[2]} points. Bar: 95% interval, ${c1[4]} to ${c1[5]}. Shaded band: tie margin, ${margin} points either side of 0. Points on the file score, which runs from zero to ten; negative means the 1,024-character window scored lower.`;
}

function render(data: Data): void {
  for (const p of document.querySelectorAll<HTMLElement>("[data-claim]")) {
    p.textContent = claim(data, p.dataset.claim!);
    p.classList.add("claim");
    p.append(" ", el("span", p.dataset.claim!, "cid"));
  }
  const c1 = data.claims.find((x) => x.id === "C1")!.display_values;
  $("#hero-diff").textContent = `${c1[2]} points`;
  $("#hero-finding").textContent = claim(data, "C3");
  $("#hero-verdict").textContent = claim(data, "C2");
  $("#hero-control").textContent = claim(data, "C5");
  chart(data);
  compactInterval.onchange = () => chart(data);

  const ev = $("#evidence");
  for (const c of data.claims) ev.append(el("li", `${c.id}: ${EVIDENCE[c.id] ?? "claims.json"}`));

  const byFile = new Map(data.cases.map((c) => [c.file, c]));
  const example = byFile.get(EXAMPLE) ?? data.cases[0];
  $("#hero-ruler").append(ruler(example, data.window));
  $("#hero-example").textContent = `${example.file}: file score ${fmt(example.arms.full.score)} with the whole file, ${fmt(example.arms.prefix1024.score)} with the first ${chars(data.window)} characters.`;

  const prefs = readPrefs(PREFS_KEY, { file: example.file, filter: "all", onlyDiff: false });
  if (!byFile.has(prefs.file)) prefs.file = example.file;
  if (!["all", "changed", "same"].includes(prefs.filter)) prefs.filter = "all";
  prefs.onlyDiff = prefs.onlyDiff === true;

  const select = $<HTMLSelectElement>("#case-select");
  const caseBox = $("#case");
  const onlyBtn = $<HTMLButtonElement>("#only-diff");
  const visible = () => data.cases.filter((c) => prefs.filter === "all" || (prefs.filter === "changed") === Math.abs(c.score_diff) > 1e-12);

  function fillSelect(): void {
    const list = visible();
    select.replaceChildren(...list.map((c) => { const o = el("option", `${c.file} (${signed(c.score_diff)})`); o.value = c.file; return o; }));
    if (!list.some((c) => c.file === prefs.file)) prefs.file = list[0].file;
    select.value = prefs.file;
  }
  function showCase(): void {
    const c = byFile.get(prefs.file)!;
    caseBox.replaceChildren();
    const h = el("h3", c.file);
    caseBox.append(h, el("p", `Pollution group: ${c.group.replace("_", " ")}. File score change, first ${chars(data.window)} characters minus whole file: ${signed(c.score_diff)}.`, "case-sum"));
    caseBox.append(ruler(c, data.window));
    const ex = el("div", undefined, "excerpts");
    ex.append(excerpt(`Last characters inside the ${chars(data.window)}-character window`, c.window_tail));
    ex.append(c.first_doubled_quote >= 0
      ? excerpt(`Around the first doubled quote, from character ${chars(c.dq_context_start)}`, c.dq_context, c.first_doubled_quote - c.dq_context_start)
      : el("p", "This file has no doubled quote."));
    caseBox.append(ex);
    const grid = el("div", undefined, "tables");
    grid.append(dialectTable(c), measuresTable(c, data, prefs.onlyDiff));
    caseBox.append(grid);
    onlyBtn.setAttribute("aria-pressed", String(prefs.onlyDiff));
    writePrefs(PREFS_KEY, prefs);
  }

  for (const r of document.querySelectorAll<HTMLInputElement>("input[name=filter]")) {
    r.checked = r.value === prefs.filter;
    r.addEventListener("change", () => { stopPlayback(); prefs.filter = r.value; fillSelect(); showCase(); });
  }
  select.addEventListener("change", () => { prefs.file = select.value; showCase(); });
  onlyBtn.addEventListener("click", () => { prefs.onlyDiff = !prefs.onlyDiff; showCase(); });
  $("#open-example").addEventListener("click", () => {
    prefs.filter = "all"; prefs.file = example.file;
    for (const r of document.querySelectorAll<HTMLInputElement>("input[name=filter]")) r.checked = r.value === "all";
    fillSelect(); showCase();
    $("#inspector").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
    select.focus({ preventScroll: true });
  });
  $("#export").addEventListener("click", () => {
    const c = byFile.get(prefs.file)!;
    downloadJson(`pollock-sniff-case-${c.file.replace(/\.csv$/, "")}.json`, {
      case: { file: c.file, window: data.window, first_doubled_quote: c.first_doubled_quote, arms: c.arms, score_diff: c.score_diff },
      source: "results/extension/progress.jsonl via website/public/data.json",
    }, data, ["C1", "C3", "C4"]);
  });

  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const stateText = $("#playstate");
  let playback: Playback | null = null;
  const stopPlayback = () => { playback?.pause(); playback = null; };
  const makePlayback = () => {
    const list = visible();
    return new Playback(list.length, 1400, (i) => { prefs.file = list[i].file; select.value = prefs.file; showCase(); },
      (s) => { stateText.textContent = s; playBtn.setAttribute("aria-pressed", String(s === "playing")); });
  };
  const syncMotion = () => { const reduce = reducedMotion.matches; playBtn.hidden = reduce; pauseBtn.hidden = reduce; stateText.hidden = reduce; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { if (!playback) playback = makePlayback(); playback.play(); });
  pauseBtn.addEventListener("click", () => playback?.pause());

  fillSelect();
  showCase();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || data.cases.length === 0 || !Array.isArray(data.measures)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    footer.hidden = false;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    footer.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
