import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  index: number; tokens: string[]; token_labels: number[]; redacted: number; outcome: string; label: number;
  own_correct: number; perm_correct: number; n_tokens: number; n_selected: number;
  own_nonneutral_selected: number; perm_nonneutral_selected: number;
}

const PREFS_KEY = "hardkuma-bench-prefs";
const LABELS = ["very negative", "negative", "neutral", "positive", "very positive"];
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const example = document.querySelector<HTMLElement>("#example")!;

const el = <K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text = ""): HTMLElementTagNameMap[K] => {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text) node.textContent = text;
  return node;
};
const share = (k: number, n: number): number | null => (n ? Math.round((k / n) * 10000) / 10000 : null);
const pct = (v: number | null): string => (v === null ? "none kept" : `${(v * 100).toFixed(1)}%`);
const mark = (ok: number): string => (ok ? "right" : "wrong");

function strip(c: Case): HTMLOListElement {
  const ol = el("ol", { class: "strip", "aria-label": `Sentence ${c.index}, ${c.n_tokens} words` });
  c.tokens.forEach((tok, i) => {
    const li = el("li", { class: c.token_labels[i] === 2 ? "tile" : "tile senti" }, tok);
    if (c.token_labels[i] !== 2) li.setAttribute("title", `word label: ${LABELS[c.token_labels[i]]}`);
    ol.append(li);
  });
  return ol;
}

function renderExample(c: Case): void {
  example.replaceChildren(
    el("p", { class: "ex-label" }, `Saved example: test sentence ${c.index}, gold label ${LABELS[c.label]}`),
    strip(c),
    el("p", { class: "ex-note" }, `With its own gates the classifier was ${mark(c.own_correct)}; with the same ${c.n_selected} gates shuffled it was ${mark(c.perm_correct)}. Underlined words carry a non-neutral SST word label.`),
  );
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const byIndex = new Map(cases.map((c) => [c.index, c]));
  const prefs = readPrefs(PREFS_KEY, { index: cases[0].index, pinned: [] as number[] });
  let current = byIndex.get(Number(prefs.index)) ?? cases[0];
  let pinned = (Array.isArray(prefs.pinned) ? prefs.pinned : []).map(Number).filter((i) => byIndex.has(i)).slice(0, 4);

  renderExample(cases[0]);

  const label = el("label", { for: "case" }, "Test sentence");
  const select = el("select", { id: "case" });
  for (const group of ["own gates only", "shuffled gates only", "both right", "both wrong"]) {
    const og = el("optgroup", { label: `Right with ${group}`.replace("Right with both right", "Right both ways").replace("Right with both wrong", "Wrong both ways") });
    for (const c of cases.filter((x) => x.outcome === group)) og.append(el("option", { value: String(c.index) }, `Sentence ${c.index}: ${c.tokens.slice(0, 5).join(" ")}`));
    select.append(og);
  }
  const view = el("div", { class: "case-view" });
  const controls = el("div", { class: "controls" });
  const play = el("button", { type: "button", id: "play" }, "Play word by word");
  const pause = el("button", { type: "button", id: "pause" }, "Pause");
  const reset = el("button", { type: "button", id: "reset" }, "Reset");
  const playstate = el("span", { id: "playstate", role: "status" }, "paused");
  const pin = el("button", { type: "button", id: "pin" }, "Add to comparison");
  const exportBtn = el("button", { type: "button", id: "export", class: "primary" }, "Export case file");
  controls.append(play, pause, reset, playstate);
  const compare = el("div", { class: "compare", id: "compare" });

  let playback: Playback | undefined;
  const save = (): void => writePrefs(PREFS_KEY, { index: current.index, pinned });

  const showCase = (): void => {
    const own = share(current.own_nonneutral_selected, current.n_selected);
    const perm = share(current.perm_nonneutral_selected, current.n_selected);
    const s = strip(current);
    const facts = el("dl", { class: "pair-list facts", id: "result" });
    const add = (k: string, v: string): void => { facts.append(el("dt", {}, k), el("dd", {}, v)); };
    add("Gold label", LABELS[current.label]);
    add("Gates above 0", `${current.n_selected} of ${current.n_tokens} words`);
    add("Own gates", `${mark(current.own_correct)}; ${current.own_nonneutral_selected} of ${current.n_selected} kept words non-neutral (${pct(own)})`);
    add("Shuffled gates", `${mark(current.perm_correct)}; ${current.perm_nonneutral_selected} of ${current.n_selected} shuffled positions non-neutral (${pct(perm)})`);
    add("Whole test split", "33.03% of kept words non-neutral against 15.72% of shuffled positions");
    if (current.redacted) add("Redaction", `${current.redacted} word replaced with [redacted]`);
    view.replaceChildren(s, facts);
    playback?.reset();
    const tiles = Array.from(s.children) as HTMLElement[];
    playback = new Playback(tiles.length, 400, (i) => tiles.forEach((t, j) => t.classList.toggle("cursor", j === i)), (st) => { playstate.textContent = st; });
    pin.disabled = pinned.includes(current.index) || pinned.length >= 4;
  };

  const showCompare = (): void => {
    if (!pinned.length) { compare.replaceChildren(el("p", { class: "muted" }, "No sentences in the comparison yet. Add up to 4.")); return; }
    const table = el("table");
    const head = el("tr");
    for (const h of ["Sentence", "Own gates", "Shuffled gates", "Kept words non-neutral, own / shuffled", ""]) head.append(el("th", { scope: "col" }, h));
    table.append(el("thead"), el("tbody"));
    table.tHead!.append(head);
    for (const i of pinned) {
      const c = byIndex.get(i)!;
      const tr = el("tr");
      const rm = el("button", { type: "button", class: "quiet", "aria-label": `Remove sentence ${i}` }, "Remove");
      rm.addEventListener("click", () => { pinned = pinned.filter((x) => x !== i); save(); showCompare(); showCase(); });
      const cell = el("td"); cell.append(rm);
      tr.append(el("td", {}, String(i)), el("td", {}, mark(c.own_correct)), el("td", {}, mark(c.perm_correct)),
        el("td", {}, `${c.own_nonneutral_selected} / ${c.perm_nonneutral_selected} of ${c.n_selected}`), cell);
      table.tBodies[0].append(tr);
    }
    const wrap = el("div", { class: "scroll-region", tabindex: "0", role: "region", "aria-label": "Comparison table" });
    wrap.append(table);
    compare.replaceChildren(wrap);
  };

  select.value = String(current.index);
  select.addEventListener("change", () => { current = byIndex.get(Number(select.value)) ?? cases[0]; save(); showCase(); });
  play.addEventListener("click", () => playback?.play());
  pause.addEventListener("click", () => playback?.pause());
  reset.addEventListener("click", () => playback?.reset());
  pin.addEventListener("click", () => { if (!pinned.includes(current.index) && pinned.length < 4) pinned.push(current.index); save(); showCompare(); showCase(); });
  exportBtn.addEventListener("click", () => {
    const chosen = (pinned.length ? pinned : [current.index]).map((i) => byIndex.get(i)!);
    const out = chosen.map((c) => ({ index: c.index, label: c.label, outcome: c.outcome, own_correct: c.own_correct, perm_correct: c.perm_correct,
      n_tokens: c.n_tokens, n_selected: c.n_selected, own_nonneutral_selected: c.own_nonneutral_selected, perm_nonneutral_selected: c.perm_nonneutral_selected,
      redacted: c.redacted, tokens: c.tokens, own_share: share(c.own_nonneutral_selected, c.n_selected), shuffled_share: share(c.perm_nonneutral_selected, c.n_selected) }));
    downloadJson("hardkuma-case-file.json", { run: data.run, split_sha256: data.split_sha256, cases: out }, data, data.claim_ids as string[]);
  });
  if (reducedMotion.matches) controls.hidden = true;

  const pickRow = el("div", { class: "pick" });
  pickRow.append(label, select);
  const actions = el("div", { class: "actions" });
  actions.append(pin, exportBtn);
  app.replaceChildren(pickRow, view, controls, el("h3", {}, "Comparison"), compare, actions,
    el("p", { class: "muted" }, "The case file carries the data hash and claim ids; tools/check_export.py checks it against the bundled data."));
  showCase();
  showCompare();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || !data.cases.length) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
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
