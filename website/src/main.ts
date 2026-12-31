import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Kernel { version: string; kernel: string; ind: string; adapt_offset: string; adapt_refit: string; diff_offset_minus_refit: string }

const PREFS_KEY = "study-088-prefs";
const SAVED = "v20/fdtd-2d-large";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const kernelSel = document.querySelector<HTMLSelectElement>("#kernel")!;
const compareSel = document.querySelector<HTMLSelectElement>("#compare")!;
const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
const playState = document.querySelector<HTMLElement>("#playstate")!;
const SVG_NS = "http://www.w3.org/2000/svg";
let wired = false;

const id = (k: Kernel) => `${k.version}/${k.kernel}`;
const label = (k: Kernel) => `${k.version} ${k.kernel}`;

function isKernel(x: unknown): x is Kernel {
  const k = x as Kernel;
  return !!k && ["version", "kernel", "ind", "adapt_offset", "adapt_refit", "diff_offset_minus_refit"].every((f) => typeof (k as unknown as Record<string, unknown>)[f] === "string");
}

function drawChart(kernels: Kernel[], selected: string): void {
  const host = document.querySelector<HTMLElement>("#chart")!;
  const rowH = 32, left = 168, right = 64, top = 28, width = 600;
  const lo = -0.2, hi = 1.2;
  const plotW = width - left - right;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * plotW;
  const groups = ["v20", "v18"];
  const height = top + kernels.length * rowH + groups.length * 24 + 40;
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Bar chart of d for 12 held-out kernels; 10 bars sit right of zero, where refit won, and 2 sit left of zero, where offset won.");
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    if (text !== undefined) el.textContent = text;
    svg.appendChild(el);
    return el;
  };
  for (const t of [0, 0.5, 1]) {
    add("line", { x1: x(t), x2: x(t), y1: top - 8, y2: height - 24, class: t === 0 ? "axis-zero" : "grid" });
    add("text", { x: x(t), y: height - 6, class: "tick", "text-anchor": "middle" }, t.toFixed(1));
  }
  let y = top;
  for (const [gi, g] of groups.entries()) {
    if (gi > 0) y += 12;
    add("text", { x: 0, y: y + 12, class: "group" }, g === "v20" ? "v20, Vitis" : "v18, SDx");
    y += 24;
    for (const k of kernels.filter((r) => r.version === g)) {
      const d = parseFloat(k.diff_offset_minus_refit);
      const on = id(k) === selected;
      const x0 = x(Math.min(0, d)), w = Math.abs(x(d) - x(0));
      add("text", { x: 0, y: y + rowH / 2 + 4, class: on ? "kname on" : "kname" }, k.kernel);
      add("rect", { x: x0, y: y + 8, width: Math.max(w, 2), height: rowH - 16, rx: 2, class: on ? "bar on" : "bar" });
      add("text", { x: d >= 0 ? x(d) + 6 : x(0) + 6, y: y + rowH / 2 + 4, class: on ? "val on" : "val" }, k.diff_offset_minus_refit);
      y += rowH;
    }
  }
  host.replaceChildren(svg);
}

function render(data: StudyData): void {
  const raw = (data as { kernels?: unknown }).kernels;
  if (!Array.isArray(raw) || raw.length !== 12 || !raw.every(isKernel)) throw new Error("kernel rows missing");
  const kernels = raw as Kernel[];
  const byId = new Map(kernels.map((k) => [id(k), k]));
  const prefs = readPrefs(PREFS_KEY, { kernel: SAVED, compare: "v18/fdtd-2d" });
  const opts = kernels.map((k) => `<option value="${id(k)}">${label(k)}</option>`).join("");
  kernelSel.innerHTML = opts;
  compareSel.innerHTML = opts;
  kernelSel.value = byId.has(prefs.kernel) ? prefs.kernel : SAVED;
  compareSel.value = byId.has(prefs.compare) ? prefs.compare : "v18/fdtd-2d";

  const show = () => {
    const a = byId.get(kernelSel.value)!, b = byId.get(compareSel.value)!;
    document.querySelector("#col-a")!.textContent = label(a);
    document.querySelector("#col-b")!.textContent = label(b);
    const rows: [string, keyof Kernel][] = [["Zero-shot", "ind"], ["Offset, 10 designs", "adapt_offset"], ["Refit, 10 designs", "adapt_refit"], ["d, offset minus refit", "diff_offset_minus_refit"]];
    document.querySelector("#evidence-body")!.innerHTML = rows.map(([n, f]) => `<tr><th scope="row">${n}</th><td>${a[f]}</td><td>${b[f]}</td></tr>`).join("");
    const winner = (k: Kernel) => (parseFloat(k.diff_offset_minus_refit) > 0 ? "refit won" : "offset won");
    document.querySelector("#verdict")!.textContent = `${label(a)}: ${winner(a)}. ${label(b)}: ${winner(b)}.`;
    drawChart(kernels, id(a));
    writePrefs(PREFS_KEY, { kernel: kernelSel.value, compare: compareSel.value });
  };
  show();
  if (wired) return;
  wired = true;
  kernelSel.addEventListener("change", show);
  compareSel.addEventListener("change", show);
  document.querySelector("#inspect")!.addEventListener("click", () => {
    kernelSel.value = SAVED;
    show();
    document.querySelector<HTMLElement>("#bench")!.focus();
    document.querySelector("#bench")!.scrollIntoView({ block: "start" });
  });
  const playback = new Playback(kernels.length, 1200, (i) => { kernelSel.value = id(kernels[i]); show(); }, (s) => {
    playState.textContent = s;
    playBtn.disabled = s === "playing";
  });
  playBtn.addEventListener("click", () => { if (playState.textContent === "done") playback.reset(); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  document.querySelector("#export")!.addEventListener("click", () => {
    const a = byId.get(kernelSel.value)!, b = byId.get(compareSel.value)!;
    downloadJson(`hlsyn-kernel-record-${a.version}-${a.kernel}.json`, { record: { kernel: a, compare: b, unit: "log2 PERF RMSE" } }, data, ["C1", "C13"]);
  });
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
