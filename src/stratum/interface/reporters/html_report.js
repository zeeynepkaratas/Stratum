"use strict";

const data = JSON.parse(document.getElementById("report-data").textContent);
const svgNamespace = "http://www.w3.org/2000/svg";
const commitSelect = document.getElementById("commit-select");

const messages = {
  tr: {
    eyebrow: "Mimari erozyon raporu",
    nav_new: "Yeni analiz", nav_offline: "Çevrimdışı rapor", theme_toggle: "Açık veya koyu tema",
    metric_commits: "İncelenen commit", metric_introduced: "Ortaya çıkan ihlal", metric_resolved: "Çözülen ihlal",
    metric_active: "Son commit’te aktif", metric_lifetime: "Ortalama ömür",
    lifetime_unit: n => `${n} commit`,
    history_complete: n => `Tam geçmiş · ${n} commit, kök commit'ten itibaren analiz edildi.`,
    history_partial: n => `Kırpılmış geçmiş · son ${n} commit. İlk commit'te zaten olan ihlaller “başlangıçta mevcut” sayılır.`,
    erosion_title: "Mimari aşınma eğrisi",
    erosion_hint: "Her sütun bir commit. Seçmek için tıkla veya ← → tuşlarını kullan.",
    legend_introduced: "İhlal başladı", legend_resolved: "İhlal çözüldü",
    lifeline_title: "İhlal yaşam çizgileri",
    lifeline_hint: "Her satır bir ihlal: başladığı commit'ten çözüldüğü commit'e kadar.",
    legend_forbidden: "Yasak bağımlılık", legend_cycle: "Döngü", legend_dependency: "Bağımlılık",
    no_violations: "Bu geçmişte hiç mimari ihlal bulunmadı.",
    commit_label: "İncelenen commit", previous: "Önceki commit", next: "Sonraki commit",
    commit_option: (i, sha, message) => `${i}. ${sha} · ${message}`,
    untitled: "İsimsiz commit",
    coverage: (a, b) => `Katman kapsamı ${a}/${b}`,
    active: n => n ? `${n} aktif ihlal` : "Temiz",
    unmatched: list => `Katmansız modüller: ${list}`,
    graph_title: "Katmanlara göre bağımlılık grafı",
    graph_count: (m, e) => `${m} modül · ${e} bağımlılık`,
    graph_empty: "Bu commit için çizilecek modül yok.",
    graph_unlayered: "Katmansız",
    graph_aria: "Katmanlara göre yönlü modül bağımlılıkları",
    events_title: "Bu commit'teki ihlal olayları",
    events_count: n => `${n} olay`,
    events_empty: "Bu commit'te ihlal olayı yok.",
    reason: "Gerekçe", fix: "Düzeltme önerisi", evidence: "Kaynak kanıtı",
    started: n => `Başladı: commit ${n}`, resolved_at: n => `Çözüldü: commit ${n}`, still_open: "Hâlâ açık",
    before_window: "Analiz aralığından önce",
    warnings_title: "Analiz uyarıları",
    footer_offline: "Tek dosya · ağ bağlantısı olmadan çalışır.",
    commits_axis: "commit",
    active_axis: "aktif ihlal",
    status: {
      new: "Yeni", ongoing: "Devam ediyor", resolved: "Çözüldü",
      reopened: "Yeniden açıldı", baseline_present: "Başlangıçta mevcut",
    },
  },
  en: {
    eyebrow: "Architecture erosion report",
    nav_new: "New analysis", nav_offline: "Offline report", theme_toggle: "Light or dark theme",
    metric_commits: "Commits analyzed", metric_introduced: "Violations introduced", metric_resolved: "Violations resolved",
    metric_active: "Active at last commit", metric_lifetime: "Average lifetime",
    lifetime_unit: n => `${n} commit${n === 1 ? "" : "s"}`,
    history_complete: n => `Complete history · ${n} commits analyzed from the root commit.`,
    history_partial: n => `Cropped history · last ${n} commits. Violations already present in the first commit count as “present at start”.`,
    erosion_title: "Architecture erosion curve",
    erosion_hint: "Each column is a commit. Click one or use the ← → keys.",
    legend_introduced: "Violation introduced", legend_resolved: "Violation resolved",
    lifeline_title: "Violation lifelines",
    lifeline_hint: "One row per violation, from the commit that introduced it to the commit that resolved it.",
    legend_forbidden: "Forbidden dependency", legend_cycle: "Cycle", legend_dependency: "Dependency",
    no_violations: "No architecture violations were found in this history.",
    commit_label: "Selected commit", previous: "Previous commit", next: "Next commit",
    commit_option: (i, sha, message) => `${i}. ${sha} · ${message}`,
    untitled: "Untitled commit",
    coverage: (a, b) => `Layer coverage ${a}/${b}`,
    active: n => n ? `${n} active violation${n === 1 ? "" : "s"}` : "Clean",
    unmatched: list => `Modules without a layer: ${list}`,
    graph_title: "Dependency graph by layer",
    graph_count: (m, e) => `${m} modules · ${e} dependencies`,
    graph_empty: "No modules to draw for this commit.",
    graph_unlayered: "No layer",
    graph_aria: "Directed module dependencies grouped by layer",
    events_title: "Violation events in this commit",
    events_count: n => `${n} event${n === 1 ? "" : "s"}`,
    events_empty: "No violation events in this commit.",
    reason: "Reason", fix: "Suggested fix", evidence: "Source evidence",
    started: n => `Introduced: commit ${n}`, resolved_at: n => `Resolved: commit ${n}`, still_open: "Still open",
    before_window: "Before the analyzed range",
    warnings_title: "Analysis warnings",
    footer_offline: "Single file · works without a network connection.",
    commits_axis: "commit",
    active_axis: "active violations",
    status: {
      new: "New", ongoing: "Ongoing", resolved: "Resolved",
      reopened: "Reopened", baseline_present: "Present at start",
    },
  },
};

const storage = {
  get(key) { try { return localStorage.getItem(key); } catch { return null; } },
  set(key, value) { try { localStorage.setItem(key, value); } catch { /* file:// may block storage */ } },
};
let language = [storage.get("stratum-lang"), data.language].find(value => value in messages) ?? "tr";
const t = key => messages[language][key];

/* ---------- helpers ---------- */

function element(name, text, className) {
  const node = document.createElement(name);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function svg(name, attributes = {}, text) {
  const node = document.createElementNS(svgNamespace, name);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function groupBy(items, keyFor) {
  const groups = new Map();
  for (const item of items) {
    const key = keyFor(item);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(item);
  }
  return groups;
}

function shorten(text, limit) {
  return text.length <= limit ? text : text.slice(0, limit - 1) + "…";
}

function showText(id, text) {
  document.getElementById(id).textContent = text;
}

const isForbidden = event => event.violation_id.includes("|forbidden|");
const kindOf = event => isForbidden(event) ? "forbidden" : "cycle";
const modulesText = event => event.modules.join(isForbidden(event) ? " → " : ", ");

/* ---------- derived data ---------- */

const commitIndex = new Map(data.commits.map((commit, index) => [commit.sha, index]));
const eventGroups = groupBy(data.events, event => event.commit_sha);
const warningGroups = groupBy(data.warnings, warning => warning.commit_sha);
const coverageByCommit = new Map(data.coverage.map(entry => [entry.commit_sha, entry]));

// One lifeline per violation identity: the intervals in which it was active.
const lifelines = (() => {
  const byId = new Map();
  for (const event of data.events) {
    const index = commitIndex.get(event.commit_sha);
    let line = byId.get(event.violation_id);
    if (!line) {
      line = { id: event.violation_id, event, spans: [] };
      byId.set(event.violation_id, line);
    }
    if (event.status === "resolved") {
      const open = line.spans.at(-1);
      if (open && open.end === null) open.end = index;
    } else if (event.status !== "ongoing") {
      line.spans.push({ start: index, end: null, baseline: event.status === "baseline_present" });
    }
    line.event = event;
  }
  return [...byId.values()].filter(line => line.spans.length).sort((a, b) => a.spans[0].start - b.spans[0].start || a.id.localeCompare(b.id));
})();
const lifelineById = new Map(lifelines.map(line => [line.id, line]));


/* ---------- static text, language and theme ---------- */

function applyLanguage() {
  document.documentElement.lang = language;
  for (const node of document.querySelectorAll("[data-i18n]")) {
    const value = t(node.dataset.i18n);
    if (typeof value === "string") node.textContent = value;
  }
  for (const node of document.querySelectorAll("[data-i18n-label]")) {
    node.setAttribute("aria-label", t(node.dataset.i18nLabel));
    node.title = t(node.dataset.i18nLabel);
  }
  for (const button of document.querySelectorAll("[data-lang]")) {
    button.setAttribute("aria-pressed", String(button.dataset.lang === language));
  }
  document.title = `${data.repository || "Stratum"} · ${t("eyebrow")}`;
}

for (const button of document.querySelectorAll("[data-lang]")) {
  button.addEventListener("click", () => {
    language = button.dataset.lang;
    storage.set("stratum-lang", language);
    render();
  });
}

const savedTheme = storage.get("stratum-theme");
if (savedTheme === "light" || savedTheme === "dark") document.documentElement.dataset.theme = savedTheme;
document.getElementById("theme-toggle").addEventListener("click", () => {
  const dark = document.documentElement.dataset.theme
    ? document.documentElement.dataset.theme === "dark"
    : matchMedia("(prefers-color-scheme: dark)").matches;
  document.documentElement.dataset.theme = dark ? "light" : "dark";
  storage.set("stratum-theme", document.documentElement.dataset.theme);
});

/* ---------- overview ---------- */

function drawOverview() {
  const count = data.commits.length;
  showText("repository", data.repository || "Git");
  showText("history-note", count ? t(data.history_complete ? "history_complete" : "history_partial")(count) : "");
  showText("metric-commits", count);
  const spans = lifelines.flatMap(line => line.spans);
  showText("metric-introduced", spans.filter(span => !span.baseline).length);
  showText("metric-resolved", spans.filter(span => span.end !== null).length);
  const active = data.commits.at(-1)?.active_count ?? 0;
  const activeNode = document.getElementById("metric-active");
  activeNode.textContent = active;
  activeNode.className = active ? "bad" : "good";
  const closed = spans.filter(span => span.end !== null && !span.baseline);
  showText("metric-lifetime", closed.length
    ? t("lifetime_unit")(Math.round(closed.reduce((sum, span) => sum + span.end - span.start, 0) / closed.length * 10) / 10)
    : "–");
  showText("generator", data.generator || "Stratum");
}

/* ---------- erosion curve ---------- */

const chart = { width: 1000, gutter: 200, top: 18, height: 170 };

function columnX(index) {
  const step = (chart.width - chart.gutter - 16) / Math.max(1, data.commits.length);
  return { x: chart.gutter + index * step, step };
}

function drawErosion(selected) {
  const container = document.getElementById("commit-track");
  if (!data.commits.length) {
    container.replaceChildren(element("p", t("events_empty"), "empty"));
    return;
  }
  const max = Math.max(1, ...data.commits.map(commit => commit.active_count));
  const bottom = chart.top + chart.height;
  const yFor = value => bottom - (value / max) * (chart.height - 10);
  const root = svg("svg", { viewBox: `0 0 ${chart.width} ${bottom + 34}`, role: "img", "aria-label": t("erosion_title") });

  for (const value of [...new Set([0, Math.ceil(max / 2), max])]) {
    root.append(
      svg("line", { x1: chart.gutter, x2: chart.width - 16, y1: yFor(value), y2: yFor(value), class: value ? "grid-line" : "axis" }),
      svg("text", { x: chart.gutter - 10, y: yFor(value) + 4, "text-anchor": "end", class: "axis-label" }, value),
    );
  }

  let path = "";
  data.commits.forEach((commit, index) => {
    const { x, step } = columnX(index);
    const y = yFor(commit.active_count);
    path += `${index ? "L" : "M"}${x} ${y} L${x + step} ${y} `;
  });
  const { x: endX, step: endStep } = columnX(data.commits.length - 1);
  root.append(
    svg("path", { d: `${path}L${endX + endStep} ${bottom} L${chart.gutter} ${bottom} Z`, class: "area" }),
    svg("path", { d: path, class: "area-line" }),
  );

  const labelEvery = Math.ceil(data.commits.length / 20);
  data.commits.forEach((commit, index) => {
    const { x, step } = columnX(index);
    const column = svg("rect", {
      x, y: chart.top - 8, width: step, height: chart.height + 8,
      class: index === selected ? "column selected" : "column",
    });
    column.append(svg("title", {}, `${index + 1}. ${commit.sha.slice(0, 7)} · ${commit.message.split("\n")[0]} · ${t("active")(commit.active_count)}`));
    column.addEventListener("click", () => selectCommit(index));
    root.append(column);
    const last = data.commits.length - 1;
    if ((index % labelEvery === 0 && last - index >= labelEvery / 2) || index === last) {
      root.append(svg("text", { x: x + step / 2, y: bottom + 18, "text-anchor": "middle", class: "axis-label" }, index + 1));
    }
    const events = eventGroups.get(commit.sha) ?? [];
    const introduced = events.filter(event => event.status === "new" || event.status === "reopened").length;
    const resolved = events.filter(event => event.status === "resolved").length;
    const y = yFor(commit.active_count);
    if (introduced) root.append(svg("circle", { cx: x + step / 2, cy: y - 9, r: 4 + Math.min(introduced, 4), class: "marker-new" }));
    if (resolved) root.append(svg("circle", { cx: x + step / 2, cy: bottom - 8, r: 4 + Math.min(resolved, 4), class: "marker-resolved" }));
  });
  const { x, step } = columnX(selected);
  root.append(
    svg("line", { x1: x + step / 2, x2: x + step / 2, y1: chart.top - 8, y2: bottom, class: "selected-line" }),
    svg("text", { x: 4, y: chart.top + 6, class: "axis-label" }, t("active_axis")),
    svg("text", { x: 4, y: bottom + 18, class: "axis-label" }, t("commits_axis")),
  );
  container.replaceChildren(root);
}

/* ---------- lifelines ---------- */

function drawLifelines(selected) {
  const container = document.getElementById("lifelines");
  if (!lifelines.length) {
    container.replaceChildren(element("p", t("no_violations"), "empty"));
    return;
  }
  const rowHeight = 34;
  const height = lifelines.length * rowHeight + 30;
  const root = svg("svg", { viewBox: `0 0 ${chart.width} ${height}`, role: "img", "aria-label": t("lifeline_title") });
  const { x: selectedX, step } = columnX(selected);
  root.append(svg("rect", { x: selectedX, y: 0, width: step, height, class: "column selected" }));

  lifelines.forEach((line, row) => {
    const y = row * rowHeight + 6;
    const kind = kindOf(line.event);
    root.append(
      svg("rect", { x: chart.gutter, y, width: chart.width - chart.gutter - 16, height: rowHeight - 8, rx: 6, class: "lane-bg" }),
      svg("text", { x: 0, y: y + 12, class: "lane-label" }, shorten(line.event.rule_id, 28)),
      svg("text", { x: 0, y: y + 25, class: "lane-sub" }, shorten(line.event.modules.map(m => m.split(".").slice(-2).join(".")).join(isForbidden(line.event) ? " → " : ", "), 32)),
    );
    for (const span of line.spans) {
      const start = columnX(span.start).x;
      const end = span.end === null ? chart.width - 16 : columnX(span.end).x;
      const bar = svg("rect", {
        x: start + 2, y: y + 5, width: Math.max(6, end - start - 4), height: rowHeight - 18, rx: 5,
        class: `bar ${kind}${span.end === null ? " open" : ""}`,
      });
      const ended = span.end === null ? t("still_open") : t("resolved_at")(span.end + 1);
      bar.append(svg("title", {}, `${line.event.rule_id} · ${modulesText(line.event)}\n${span.baseline ? t("before_window") : t("started")(span.start + 1)} · ${ended}`));
      bar.addEventListener("click", () => selectCommit(span.start, line.id));
      root.append(bar);
      if (span.end !== null) root.append(svg("circle", { cx: end, cy: y + 13, r: 4, class: "bar-cap" }));
    }
  });
  container.replaceChildren(root);
}

/* ---------- layered dependency graph ---------- */

const arrowGutter = 18;
const node = { width: 150, height: 30, gapX: 14, gapY: 14, label: 130, pad: 14 };

// Layer membership comes from the analysis (Python fnmatch), so the graph uses the engine's own matching.
function graphLayout(modules, layerOf) {
  const bands = new Map((data.layers ?? []).map(name => [name, []]));
  const unlayered = [];
  for (const module of modules) {
    const band = bands.get(layerOf[module]);
    (band ?? unlayered).push(module);
  }
  const rows = [...bands].filter(([, items]) => items.length);
  if (unlayered.length) rows.push([t("graph_unlayered"), unlayered]);

  const perRow = Math.max(3, Math.min(6, Math.ceil(Math.sqrt(modules.length * 1.6))));
  const width = node.label + perRow * (node.width + node.gapX) + node.pad;
  const positions = new Map();
  const sections = [];
  let top = node.pad;
  let firstRow = 0;
  for (const [name, items] of rows) {
    const lines = Math.ceil(items.length / perRow);
    const height = lines * (node.height + node.gapY) + node.gapY;
    sections.push({ name, top, height, count: items.length });
    items.forEach((module, index) => {
      const x = node.label + (index % perRow) * (node.width + node.gapX) + node.width / 2;
      const row = Math.floor(index / perRow);
      const y = top + node.gapY + row * (node.height + node.gapY) + node.height / 2;
      positions.set(module, { x, y, row: firstRow + row });
    });
    firstRow += lines;
    top += height + 8;
  }
  return { width, height: top + node.pad - 8, positions, sections };
}

function arrowMarker(type) {
  const marker = svg("marker", {
    id: `arrow-${type}`, viewBox: "0 0 10 10", markerWidth: 7, markerHeight: 7, refX: 9, refY: 5, orient: "auto-start-reverse",
  });
  marker.append(svg("path", { d: "M0 0 L10 5 L0 10 Z", class: `marker ${type}` }));
  return marker;
}

function edgePath(start, end, paired, width) {
  if (start === end) {
    const { x, y } = start;
    return `M${x + node.width / 2 - 10} ${y - node.height / 2} c 26 -30, 40 10, 10 ${node.height / 2 + 2}`;
  }
  const halfW = node.width / 2;
  const halfH = node.height / 2;
  const dx = end.x - start.x;
  const dy = end.y - start.y;
  if (Math.abs(dy) < 4) {
    const direction = Math.sign(dx) || 1;
    const lift = paired ? -26 : -18 - Math.min(60, Math.abs(dx) / 8);
    const x1 = start.x + direction * halfW * 0.6, x2 = end.x - direction * halfW * 0.6;
    const yBase = start.y - halfH;
    return `M${x1} ${yBase} C${x1} ${yBase + lift}, ${x2} ${yBase + lift}, ${x2} ${yBase}`;
  }
  const down = dy > 0;
  const offset = paired ? (down ? 14 : -14) : 0;
  const x1 = start.x + offset, y1 = start.y + (down ? halfH : -halfH);
  const x2 = end.x + offset, y2 = end.y + (down ? -halfH : halfH);
  if (Math.abs(start.row - end.row) > 1) {
    // Leave the source row before crossing to the clear margin beside the intermediate nodes.
    const step = down ? node.gapY / 2 : -node.gapY / 2;
    const corridor = width + arrowGutter * (paired && !down ? 1 / 3 : 1 / 2);
    const entryX = paired ? x2 : x2 + node.gapX;
    return `M${x1} ${y1} V${y1 + step} H${corridor} V${y2 - step} H${entryX} V${y2}`;
  }
  const bend = Math.max(24, Math.abs(y2 - y1) / 2);
  return `M${x1} ${y1} C${x1} ${y1 + (down ? bend : -bend)}, ${x2} ${y2 - (down ? bend : -bend)}, ${x2} ${y2}`;
}

let graphState = null;

function drawGraph(graph, events) {
  const container = document.getElementById("graph");
  const { modules, edges } = graph ?? { modules: [], edges: [] };
  showText("graph-count", t("graph_count")(modules.length, edges.length));
  container.classList.remove("focusing");
  if (!modules.length) {
    container.replaceChildren(element("p", t("graph_empty"), "empty"));
    graphState = null;
    return;
  }

  const active = events.filter(event => event.status !== "resolved");
  const forbidden = new Set(active.filter(isForbidden).map(event => JSON.stringify(event.modules)));
  const cycles = active.filter(event => !isForbidden(event)).map(event => new Set(event.modules));
  const forbiddenModules = new Set(active.filter(isForbidden).flatMap(event => event.modules));
  const edgeKeys = new Set(edges.map(edge => JSON.stringify(edge)));
  const { width, height, positions, sections } = graphLayout(modules, graph.layers ?? {});
  const canvasWidth = width + arrowGutter;
  const root = svg("svg", { viewBox: `0 0 ${canvasWidth} ${height}`, role: "img", "aria-label": t("graph_aria") });
  root.style.maxWidth = `${canvasWidth * 1.15}px`;
  const definitions = svg("defs");
  definitions.append(...["normal", "cycle", "forbidden"].map(arrowMarker));
  root.append(definitions);

  for (const section of sections) {
    root.append(
      svg("rect", { x: 6, y: section.top, width: width - 12, height: section.height, rx: 10, class: "band" }),
      svg("text", { x: 18, y: section.top + 22, class: "band-label" }, shorten(section.name, 14)),
      svg("text", { x: 18, y: section.top + 38, class: "band-count" }, section.count),
    );
  }

  const edgeNodes = [];
  const ordered = [...edges].sort(([a, b], [c, d]) => {
    const rank = ([source, target]) => forbidden.has(JSON.stringify([source, target])) ? 2
      : cycles.some(group => group.has(source) && group.has(target)) ? 1 : 0;
    return rank([a, b]) - rank([c, d]);
  });
  for (const [source, target] of ordered) {
    let type = "normal";
    if (forbidden.has(JSON.stringify([source, target]))) type = "forbidden";
    else if (cycles.some(group => group.has(source) && group.has(target))) type = "cycle";
    const paired = edgeKeys.has(JSON.stringify([target, source]));
    const path = svg("path", {
      class: `edge ${type}`, d: edgePath(positions.get(source), positions.get(target), paired, width),
      "marker-end": `url(#arrow-${type})`,
    });
    path.append(svg("title", {}, `${source} → ${target}`));
    path.dataset.source = source;
    path.dataset.target = target;
    edgeNodes.push(path);
    root.append(path);
  }

  const nodeElements = new Map();
  for (const [name, { x, y }] of positions) {
    let className = "graph-node";
    if (cycles.some(cycle => cycle.has(name))) className += " cycle";
    if (forbiddenModules.has(name)) className += " forbidden";
    const group = svg("g", { class: className, tabindex: 0 });
    const parts = name.split(".");
    group.append(
      svg("title", {}, name),
      svg("rect", { x: x - node.width / 2, y: y - node.height / 2, width: node.width, height: node.height, rx: 8 }),
      svg("text", { x, y: y + 4, "text-anchor": "middle" }, shorten(parts.slice(-2).join("."), 20)),
    );
    group.addEventListener("mouseenter", () => focusGraph([name], true));
    group.addEventListener("focus", () => focusGraph([name], true));
    group.addEventListener("mouseleave", () => focusGraph(null));
    group.addEventListener("blur", () => focusGraph(null));
    nodeElements.set(name, group);
    root.append(group);
  }
  container.replaceChildren(root);
  graphState = { container, edgeNodes, nodeElements };
}

// Highlight a module set: its incident edges (neighborhood) or only the edges among the set (violation).
function focusGraph(modules, neighborhood = false) {
  if (!graphState) return;
  const { container, edgeNodes, nodeElements } = graphState;
  container.classList.toggle("focusing", Boolean(modules));
  for (const item of [...edgeNodes, ...nodeElements.values()]) item.classList.remove("focus");
  if (!modules) return;
  const set = new Set(modules);
  for (const edge of edgeNodes) {
    const { source, target } = edge.dataset;
    const match = neighborhood ? set.has(source) || set.has(target) : set.has(source) && set.has(target);
    if (match) {
      edge.classList.add("focus");
      nodeElements.get(source)?.classList.add("focus");
      nodeElements.get(target)?.classList.add("focus");
    }
  }
  for (const module of set) nodeElements.get(module)?.classList.add("focus");
}

/* ---------- events ---------- */

function lifeText(event) {
  const line = lifelineById.get(event.violation_id);
  const index = commitIndex.get(event.commit_sha);
  const span = line?.spans.findLast(item => item.start <= index) ?? line?.spans[0];
  if (!span) return "";
  const start = span.baseline ? t("before_window") : t("started")(span.start + 1);
  return `${start} · ${span.end === null ? t("still_open") : t("resolved_at")(span.end + 1)}`;
}

function eventCard(event) {
  const details = element("details", undefined, `event kind-${kindOf(event)}`);
  details.dataset.violation = event.violation_id;
  const summary = element("summary");
  const title = element("span", undefined, "event-title");
  title.append(element("strong", event.rule_id), element("span", t("status")[event.status], `status ${event.status}`));
  summary.append(title, element("span", modulesText(event), "event-modules"), element("span", lifeText(event), "event-life"));

  const body = element("div", undefined, "event-body");
  const section = (heading, content) => {
    const wrapper = element("div");
    wrapper.append(element("h3", heading), content);
    return wrapper;
  };
  const evidence = element("ul", undefined, "evidence");
  for (const item of event.evidence) {
    const entry = element("li");
    entry.append(element("span", `${item.file_path}:${item.line_number}`, "location mono"), element("pre", item.statement));
    evidence.append(entry);
  }
  body.append(
    section(t("reason"), element("p", event.reason)),
    section(t("fix"), element("p", event.suggestion)),
    section(t("evidence"), evidence),
  );
  details.append(summary, body);
  const focus = () => focusGraph(event.modules);
  summary.addEventListener("mouseenter", focus);
  summary.addEventListener("mouseleave", () => focusGraph(null));
  return details;
}

/* ---------- commit selection ---------- */

let selectedIndex = data.commits.reduce(
  (best, commit, index) => best < 0 || commit.active_count >= data.commits[best].active_count ? index : best, -1,
);
let focusedViolation = null;

function fillSelect() {
  commitSelect.replaceChildren(...data.commits.map((commit, index) => element(
    "option", t("commit_option")(index + 1, commit.sha.slice(0, 7), shorten(commit.message.split("\n")[0] || t("untitled"), 70)),
  )));
  commitSelect.disabled = !data.commits.length;
}

function selectCommit(index, violation = null) {
  if (!data.commits.length) return;
  selectedIndex = Math.max(0, Math.min(data.commits.length - 1, index));
  focusedViolation = violation;
  drawSelection();
}

function drawSelection() {
  const commit = data.commits[selectedIndex];
  commitSelect.selectedIndex = selectedIndex;
  document.getElementById("previous-commit").disabled = !commit || selectedIndex === 0;
  document.getElementById("next-commit").disabled = !commit || selectedIndex === data.commits.length - 1;
  const coverage = coverageByCommit.get(commit?.sha);
  const events = eventGroups.get(commit?.sha) ?? [];
  const warnings = warningGroups.get(commit?.sha) ?? [];

  showText("commit-sha", commit ? commit.sha.slice(0, 12) : "");
  showText("commit-time", commit ? commit.committed_at.replace("T", " ").slice(0, 16) : t("events_empty"));
  showText("commit-coverage", coverage ? t("coverage")(coverage.matched_modules, coverage.total_modules) : "");
  const activeChip = document.getElementById("commit-active");
  activeChip.textContent = commit ? t("active")(commit.active_count) : "";
  activeChip.className = commit?.active_count ? "chip alert" : "chip ok";
  const unmatched = coverage?.unmatched_modules ?? [];
  document.getElementById("commit-unmatched").hidden = !unmatched.length;
  showText("commit-unmatched", t("unmatched")(unmatched.join(", ")));

  showText("event-count", t("events_count")(events.length));
  const cards = events.map(eventCard);
  document.getElementById("events").replaceChildren(...(cards.length ? cards : [element("p", t("events_empty"), "empty")]));
  document.getElementById("warning-panel").hidden = !warnings.length;
  document.getElementById("warnings").replaceChildren(...warnings.map(warning => element("li", warning.message)));

  drawGraph(commit ? data.graphs[commit.sha] : undefined, events);
  drawErosion(selectedIndex);
  drawLifelines(selectedIndex);

  const target = cards.find(card => card.dataset.violation === focusedViolation)
    ?? cards.find(card => card.classList.contains("kind-forbidden") || card.classList.contains("kind-cycle"));
  const opening = cards.find(card => card.dataset.violation === focusedViolation)
    ?? cards.find(card => card.querySelector(".status.new, .status.reopened"));
  if (opening) opening.open = true;
  else if (target && focusedViolation) target.open = true;
}

function render() {
  applyLanguage();
  drawOverview();
  fillSelect();
  drawSelection();
}

commitSelect.addEventListener("change", () => selectCommit(commitSelect.selectedIndex));
document.getElementById("previous-commit").addEventListener("click", () => selectCommit(selectedIndex - 1));
document.getElementById("next-commit").addEventListener("click", () => selectCommit(selectedIndex + 1));
document.addEventListener("keydown", event => {
  if (event.target instanceof HTMLInputElement || event.target instanceof HTMLSelectElement) return;
  if (event.key === "ArrowLeft") selectCommit(selectedIndex - 1);
  if (event.key === "ArrowRight") selectCommit(selectedIndex + 1);
});

render();
