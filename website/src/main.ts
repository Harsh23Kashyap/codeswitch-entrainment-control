import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface ClassScores { partner: number; nonpartner_matched: number; nonpartner_all: number; n_nonpartner: number }
interface Speaker { spk: string; eshare: number; partner_eshare: number; n_tokens: number; classes: Record<string, ClassScores> }
interface Case { conv: string; speakers: Speaker[]; adv: Record<string, { matched: number; paper: number }> }
interface Site extends StudyData {
  claims: { id: string; text: string; label: string; display_values: string[] }[];
  source: { results: string; results_sha256: string; validation: string };
  k_match: number;
  classes: { key: string; label: string }[];
  cases: Case[];
}
type Control = "matched" | "paper";
interface Prefs { conv: string; cls: string; control: Control }

const PREFS_KEY = "study-046-inspector";
const CHART_CLASS = "top100_corpus";
const CASE_CLAIMS = ["C1", "C2", "C4", "C9", "C10", "C15", "C16"];
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element>(sel: string) => document.querySelector<T>(sel)!;

const f3 = (x: number) => x.toFixed(3);
const f2 = (x: number) => x.toFixed(2);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function fillClaims(data: Site): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    const c = byId.get(node.dataset.claim!);
    if (!c) throw new Error(`claim ${node.dataset.claim} missing from data.json`);
    node.textContent = c.text + " ";
    node.append(el("span", "label", c.label));
  });
}

// The signature: a CHAT speaker code with a tick on a 0 to 1 English-share ruler.
function speakerCode(s: Speaker): HTMLElement {
  const row = el("div", "spk");
  row.append(el("span", "code mono", `*${s.spk}:`));
  const ruler = el("span", "ruler");
  ruler.setAttribute("aria-hidden", "true");
  const tick = el("span", "tick");
  tick.style.left = `${(s.eshare * 100).toFixed(1)}%`;
  ruler.append(tick);
  row.append(ruler);
  row.append(el("span", "share mono", `English share ${f2(s.eshare)}`));
  return row;
}

function scoreList(s: Speaker, cls: string, k: number): HTMLElement {
  const c = s.classes[cls];
  const dl = el("dl", "pair-list scores");
  const add = (term: string, value: string, mark?: string) => {
    const dt = el("dt", undefined, term);
    const dd = el("dd", "mono" + (mark ? ` ${mark}` : ""), value);
    dl.append(dt, dd);
  };
  add("Against the partner", f3(c.partner));
  add(`Against the ${k} matched non-partners`, f3(c.nonpartner_matched), "is-matched");
  add(`Against all ${c.n_nonpartner} non-partners`, f3(c.nonpartner_all));
  return dl;
}

function renderExample(data: Site, example: Case): void {
  const box = $<HTMLElement>("#example");
  box.replaceChildren();
  box.append(el("p", "file mono", `${example.conv}.cha`));
  for (const s of example.speakers) {
    box.append(speakerCode(s));
    box.append(scoreList(s, CHART_CLASS, data.k_match));
  }
  const a = example.adv[CHART_CLASS];
  box.append(el("p", "example-sum", `Top-100 corpus words. Partner advantage over matched non-partners ${f3(a.matched)}, over all non-partners ${f3(a.paper)}, in Equation 1 units.`));
}

function sortedCases(data: Site, control: Control): Case[] {
  return [...data.cases].sort((x, y) => x.adv[CHART_CLASS][control] - y.adv[CHART_CLASS][control] || x.conv.localeCompare(y.conv));
}

function renderChart(data: Site, order: Case[], selected: string): void {
  const rowH = 22, top = 28, left = 96, right = 20, width = 540;
  const height = top + order.length * rowH + 12;
  const values = data.cases.flatMap((c) => [c.adv[CHART_CLASS].matched, c.adv[CHART_CLASS].paper]);
  const lo = Math.min(-0.2, Math.floor(Math.min(...values) * 5) / 5);
  const hi = Math.max(0.2, Math.ceil(Math.max(...values) * 5) / 5);
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (width - left - right);
  const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, width: "100%", role: "img", "aria-labelledby": "chart-title" });
  const title = svg("title", { id: "chart-title" });
  title.textContent = `Partner advantage for each of the ${order.length} evaluation conversations under both controls; ${selected} is highlighted.`;
  root.append(title);
  for (let t = lo; t <= hi + 1e-9; t += 0.2) {
    const v = Math.round(t * 10) / 10;
    root.append(svg("line", { x1: x(v), x2: x(v), y1: top - 6, y2: height - 8, class: v === 0 ? "zero" : "grid" }));
    const label = svg("text", { x: x(v), y: top - 12, class: "tick-label", "text-anchor": "middle" });
    label.textContent = v === 0 ? "0" : v.toFixed(1);
    root.append(label);
  }
  order.forEach((c, i) => {
    const y = top + i * rowH + rowH / 2;
    const a = c.adv[CHART_CLASS];
    if (c.conv === selected) root.append(svg("rect", { x: 0, y: y - rowH / 2, width, height: rowH, class: "row-band" }));
    const name = svg("text", { x: left - 10, y: y + 4, "text-anchor": "end", class: "row-label" + (c.conv === selected ? " is-selected" : "") });
    name.textContent = c.conv;
    root.append(name);
    root.append(svg("line", { x1: x(a.paper), x2: x(a.matched), y1: y, y2: y, class: "join" }));
    root.append(svg("circle", { cx: x(a.paper), cy: y, r: 5, class: "mark-paper" }));
    root.append(svg("circle", { cx: x(a.matched), cy: y, r: 5, class: "mark-matched" }));
  });
  $<HTMLElement>("#chart").replaceChildren(root);
}

function render(data: Site): void {
  fillClaims(data);
  const byConv = new Map(data.cases.map((c) => [c.conv, c]));
  const classKeys = new Set(data.classes.map((c) => c.key));
  const example = sortedCases(data, "matched")[Math.floor(data.cases.length / 2)];
  renderExample(data, example);

  const saved = readPrefs<Prefs>(PREFS_KEY, { conv: example.conv, cls: CHART_CLASS, control: "matched" });
  const state: Prefs = {
    conv: byConv.has(saved.conv) ? saved.conv : example.conv,
    cls: classKeys.has(saved.cls) ? saved.cls : CHART_CLASS,
    control: saved.control === "paper" ? "paper" : "matched",
  };

  const caseSel = $<HTMLSelectElement>("#case");
  const clsSel = $<HTMLSelectElement>("#cls");
  caseSel.replaceChildren(...[...data.cases].sort((a, b) => a.conv.localeCompare(b.conv, "en", { numeric: true })).map((c) => new Option(c.conv, c.conv)));
  clsSel.replaceChildren(...data.classes.map((c) => new Option(c.label, c.key)));

  const update = () => {
    const c = byConv.get(state.conv)!;
    const clsLabel = data.classes.find((k) => k.key === state.cls)!.label;
    caseSel.value = state.conv;
    clsSel.value = state.cls;
    document.querySelectorAll<HTMLInputElement>("input[name=control]").forEach((r) => { r.checked = r.value === state.control; });
    $<HTMLElement>("#case-title").textContent = `${c.conv}.cha`;
    const a = c.adv[state.cls];
    const lead = state.control === "matched"
      ? `over matched non-partners ${f3(a.matched)}, over all non-partners ${f3(a.paper)}`
      : `over all non-partners ${f3(a.paper)}, over matched non-partners ${f3(a.matched)}`;
    $<HTMLElement>("#case-summary").textContent = `${clsLabel}. Partner advantage ${lead}, in Equation 1 units.`;
    const ev = $<HTMLElement>("#evidence");
    ev.replaceChildren(...c.speakers.map((s) => {
      const card = el("div", "speaker-card");
      card.append(speakerCode(s));
      card.append(el("p", "meta", `${s.n_tokens.toLocaleString("en-US")} tokens; partner's English share ${f2(s.partner_eshare)}`));
      card.append(scoreList(s, state.cls, data.k_match));
      return card;
    }));
    renderChart(data, sortedCases(data, state.control), state.conv);
    writePrefs(PREFS_KEY, state);
  };

  caseSel.addEventListener("change", () => { state.conv = caseSel.value; update(); });
  clsSel.addEventListener("change", () => { state.cls = clsSel.value; update(); });
  document.querySelectorAll<HTMLInputElement>("input[name=control]").forEach((r) => r.addEventListener("change", () => {
    if (r.checked) { state.control = r.value === "paper" ? "paper" : "matched"; update(); }
  }));

  $<HTMLAnchorElement>("#example-open").addEventListener("click", (e) => {
    e.preventDefault();
    state.conv = example.conv;
    state.cls = CHART_CLASS;
    update();
    $<HTMLElement>("#inspector").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    caseSel.focus({ preventScroll: true });
  });

  const play = $<HTMLButtonElement>("#play");
  const pause = $<HTMLButtonElement>("#pause");
  const playstate = $<HTMLElement>("#playstate");
  let order = sortedCases(data, state.control);
  const playback = new Playback(data.cases.length, 900, (i) => { state.conv = order[i].conv; update(); }, (s) => {
    playstate.textContent = s;
    pause.disabled = s !== "playing";
    play.disabled = s === "playing";
  });
  play.addEventListener("click", () => {
    order = sortedCases(data, state.control);
    playback.jump(0);
    playback.play();
  });
  pause.addEventListener("click", () => playback.pause());
  const applyMotion = () => {
    play.hidden = reducedMotion.matches;
    pause.hidden = reducedMotion.matches;
    $<HTMLElement>("#motion-note").hidden = !reducedMotion.matches;
    if (reducedMotion.matches) playback.pause();
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();

  $<HTMLButtonElement>("#export").addEventListener("click", () => {
    const c = byConv.get(state.conv)!;
    downloadJson(`study-046-case-${c.conv}-${state.cls}.json`, {
      case: {
        conv: c.conv, cls: state.cls, control: state.control, k_match: data.k_match,
        speakers: c.speakers.map((s) => ({ spk: s.spk, eshare: s.eshare, partner_eshare: s.partner_eshare, n_tokens: s.n_tokens, scores: s.classes[state.cls] })),
        advantage: c.adv[state.cls],
      },
      source: data.source,
    }, data, CASE_CLAIMS);
  });

  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Site;
    if (!Array.isArray(data.cases) || !Array.isArray(data.classes)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
