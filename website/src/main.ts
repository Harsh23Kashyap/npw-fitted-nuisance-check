import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Repetition {
  rep: number;
  line: number;
  mae: Record<string, number>;
  d: number;
  n_treated: number;
  s_omega: number;
  s_tau: number;
  slope_fitted: number;
  slope_matched: number;
}
interface Cohort { n: number; mean: number; ci95: [number, number]; margin: number; decision: string; rep_first: number; rep_last: number }
interface Claim { id: string; text: string; label: string; evidence: string[]; display_values: string[] }

const PREFS_KEY = "study-107-bench";
const ARM_NAMES: Record<string, string> = {
  "Standard": "Standard, control rows only",
  "Naive": "Naive, both arms pooled",
  "NPW v=0.01": "NPW, paper's noise at v = 0.01",
  "NPW fitted": "NPW fitted",
  "NPW matched": "NPW matched",
};
const EXPORT_CLAIMS = ["C1", "C5", "C7"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function comb(el: HTMLElement, text: string): void {
  el.replaceChildren();
  el.setAttribute("role", "text");
  const sr = document.createElement("span");
  sr.className = "sr-only";
  sr.textContent = text;
  const boxes = document.createElement("span");
  boxes.className = "comb-boxes";
  boxes.setAttribute("aria-hidden", "true");
  for (const ch of text) {
    const b = document.createElement("span");
    b.className = ch === "." || ch === "-" ? "comb-box comb-mark" : "comb-box";
    b.textContent = ch;
    boxes.append(b);
  }
  el.append(sr, boxes);
}

const fmtD = (v: number) => (v < 0 ? "-" : "") + Math.abs(v).toFixed(5);
const fmtMae = (v: number) => v.toFixed(4);
const fmtSlope = (v: number) => v.toFixed(3);

function renderClaims(claims: Claim[]): void {
  const byId = new Map(claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => {
    const c = byId.get(el.dataset.claim!);
    if (!c) throw new Error(`claim ${el.dataset.claim} missing`);
    const tag = document.createElement("span");
    tag.className = "claim-tag";
    tag.textContent = `${c.id}, ${c.label}`;
    el.replaceChildren(document.createTextNode(c.text + " "), tag);
  });
  const list = $("#evidence-list");
  list.replaceChildren(...claims.map((c) => {
    const li = document.createElement("li");
    const head = document.createElement("p");
    head.className = "claim-tag";
    head.textContent = `${c.id}, ${c.label}`;
    const files = document.createElement("p");
    files.className = "mono evidence-paths";
    files.textContent = c.evidence.join("  ");
    li.append(head, files);
    return li;
  }));
}

function render(data: StudyData): void {
  const claims = data.claims as unknown as Claim[];
  const reps = data.repetitions as Repetition[];
  const cohort = data.cohort as Cohort;
  const arms = data.arms as string[];
  if (!Array.isArray(reps) || reps.length === 0 || !cohort || !Array.isArray(arms)) throw new Error("unexpected data shape");
  renderClaims(claims);
  const byRep = new Map(reps.map((r) => [r.rep, r]));
  const saved = byRep.get(data.saved_rep as number)!;

  $("#saved-rep").textContent = String(saved.rep);
  comb($("#saved-d"), fmtD(saved.d));
  comb($("#saved-s"), fmtSlope(saved.s_omega));
  comb($("#saved-n"), `${saved.n_treated}/200`);

  const repSel = $<HTMLSelectElement>("#rep");
  const cmpSel = $<HTMLSelectElement>("#cmp");
  const options = (sel: HTMLSelectElement) => sel.replaceChildren(...reps.map((r) => new Option(`Repetition ${r.rep}`, String(r.rep))));
  options(repSel);
  options(cmpSel);

  const largest = reps.reduce((a, b) => (b.d > a.d ? b : a));
  const prefs = readPrefs(PREFS_KEY, { rep: saved.rep, cmp: largest.rep });
  const state = {
    rep: byRep.has(Number(prefs.rep)) ? Number(prefs.rep) : saved.rep,
    cmp: byRep.has(Number(prefs.cmp)) ? Number(prefs.cmp) : largest.rep,
  };

  const strip = $("#strip") as unknown as SVGSVGElement;
  const W = 720, L = 40, R = 16;
  const lo = -0.015, hi = 0.04;
  const x = (v: number) => L + ((v - lo) / (hi - lo)) * (W - L - R);
  const NS = "http://www.w3.org/2000/svg";
  const el = (name: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text !== undefined) n.textContent = text;
    return n;
  };
  // Vertical position is a fixed spread by record order so that equal differences do not hide each other.
  const yOf = (i: number) => 40 + ((i * 37) % 100);
  strip.replaceChildren();
  strip.append(el("rect", { x: x(cohort.ci95[0]), y: 28, width: x(cohort.ci95[1]) - x(cohort.ci95[0]), height: 124, class: "band" }));
  for (const t of [-0.01, 0, 0.01, 0.02, 0.03, 0.04]) {
    strip.append(el("line", { x1: x(t), x2: x(t), y1: 24, y2: 156, class: t === 0 ? "axis-zero" : "grid" }));
    strip.append(el("text", { x: x(t), y: 176, class: "tick", "text-anchor": "middle" }, t === 0 ? "0" : t.toFixed(2)));
  }
  strip.append(el("line", { x1: x(cohort.margin), x2: x(cohort.margin), y1: 24, y2: 156, class: "margin" }));
  strip.append(el("text", { x: x(cohort.margin) - 4, y: 18, class: "tick", "text-anchor": "end" }, "margin"));
  strip.append(el("line", { x1: x(cohort.mean), x2: x(cohort.mean), y1: 24, y2: 156, class: "mean" }));
  strip.append(el("text", { x: x(cohort.mean) + 4, y: 18, class: "tick" }, "mean"));
  strip.append(el("text", { x: W - R, y: 196, class: "tick", "text-anchor": "end" }, "fitted minus matched error"));
  reps.forEach((r, i) => strip.append(el("circle", { cx: x(r.d), cy: yOf(i), r: 3.5, class: "dot" })));
  const marks = el("g", {});
  strip.append(marks);

  function sheet(prefix: string, r: Repetition): void {
    $(`#${prefix}-rep`).textContent = String(r.rep);
    comb($(`#${prefix}-d`), fmtD(r.d));
    comb($(`#${prefix}-s`), fmtSlope(r.s_omega));
    comb($(`#${prefix}-n`), `${r.n_treated}/200`);
  }

  function update(): void {
    const a = byRep.get(state.rep)!, b = byRep.get(state.cmp)!;
    repSel.value = String(a.rep);
    cmpSel.value = String(b.rep);
    sheet("sel", a);
    sheet("cmp", b);
    $("#arms-body").replaceChildren(...arms.map((arm) => {
      const tr = document.createElement("tr");
      const th = document.createElement("th");
      th.scope = "row";
      th.textContent = ARM_NAMES[arm] ?? arm;
      const t1 = document.createElement("td");
      t1.textContent = fmtMae(a.mae[arm]);
      const t2 = document.createElement("td");
      t2.textContent = fmtMae(b.mae[arm]);
      tr.append(th, t1, t2);
      return tr;
    }));
    const idx = reps.indexOf(a);
    $<HTMLButtonElement>("#prev").disabled = idx === 0;
    $<HTMLButtonElement>("#next").disabled = idx === reps.length - 1;
    const ia = reps.indexOf(a), ib = reps.indexOf(b);
    marks.replaceChildren(
      el("circle", { cx: x(b.d), cy: yOf(ib), r: 7, class: "ring" }),
      el("circle", { cx: x(a.d), cy: yOf(ia), r: 7, class: "picked" }),
    );
    writePrefs(PREFS_KEY, state);
  }

  repSel.addEventListener("change", () => { playback.pause(); state.rep = Number(repSel.value); update(); });
  cmpSel.addEventListener("change", () => { state.cmp = Number(cmpSel.value); update(); });
  $("#prev").addEventListener("click", () => { playback.pause(); const i = reps.findIndex((r) => r.rep === state.rep); if (i > 0) { state.rep = reps[i - 1].rep; update(); } });
  $("#next").addEventListener("click", () => { playback.pause(); const i = reps.findIndex((r) => r.rep === state.rep); if (i < reps.length - 1) { state.rep = reps[i + 1].rep; update(); } });
  $("#open-saved").addEventListener("click", () => {
    state.rep = saved.rep;
    update();
    $("#bench").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    repSel.focus({ preventScroll: true });
  });

  const bySlope = [...reps].sort((p, q) => p.s_omega - q.s_omega);
  const playBtn = $<HTMLButtonElement>("#play");
  const playState = $("#playstate");
  let playing = false;
  const playback = new Playback(bySlope.length, 80, (i) => { state.rep = bySlope[i].rep; update(); }, (s) => {
    playing = s === "playing";
    playState.textContent = s;
    playBtn.textContent = s === "playing" ? "Pause" : s === "done" ? "Replay by calibration slope" : "Play by calibration slope";
    playBtn.setAttribute("aria-pressed", String(s === "playing"));
  });
  playBtn.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    if (playState.textContent === "done") playback.reset();
    playback.play();
  });
  const applyMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    playState.hidden = reducedMotion.matches;
    $("#reduced-note").hidden = !reducedMotion.matches;
    if (reducedMotion.matches) playback.pause();
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();

  $("#export").addEventListener("click", () => {
    const a = byRep.get(state.rep)!, b = byRep.get(state.cmp)!;
    downloadJson(`npw-repetitions-${a.rep}-vs-${b.rep}.json`, {
      source: "results/extension/run-1/progress.jsonl",
      selected: a,
      compared: b,
      selected_minus_compared: { d: a.d - b.d, s_omega: a.s_omega - b.s_omega },
    }, data, EXPORT_CLAIMS);
  });

  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded from the sealed run";
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
