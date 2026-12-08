"use strict";

const data = JSON.parse(document.getElementById("report-data").textContent);
const commitSelect = document.getElementById("commit-select");
const svgNamespace = "http://www.w3.org/2000/svg";
const statusLabels = {
  new: "Yeni", ongoing: "Devam ediyor", resolved: "Çözüldü",
  reopened: "Yeniden açıldı", baseline_present: "Başlangıçta mevcut",
};

function element(name, text, className) {
  const node = document.createElement(name);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function svgElement(name, attributes, text) {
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

function eventCard(event) {
  const details = element("details", undefined, "event");
  const summary = element("summary");
  const status = element("span", statusLabels[event.status], "status");
  status.classList.add(event.status);
  const modules = event.modules.join(event.violation_id.includes("|forbidden|") ? " → " : ", ");
  summary.append(element("strong", event.rule_id), status, element("span", modules, "event-modules"));
  const body = element("div", undefined, "event-body");
  const explanation = element("dl");
  explanation.append(
    element("dt", "Gerekçe"), element("dd", event.reason),
    element("dt", "Düzeltme önerisi"), element("dd", event.suggestion),
    element("dt", "Kaynak kanıtı"),
  );
  const evidence = element("ul");
  for (const item of event.evidence) {
    const entry = element("li", `${item.file_path}:${item.line_number}`);
    entry.append(element("pre", item.statement));
    evidence.append(entry);
  }
  const evidenceBody = element("dd");
  evidenceBody.append(evidence);
  explanation.append(evidenceBody);
  body.append(explanation);
  details.append(summary, body);
  return details;
}

function graphLayout(modules) {
  const positions = new Map();
  const groups = [...groupBy(modules, name => name.split(".").slice(0, 2).join("."))];
  const columns = Math.min(3, groups.length);
  const width = columns * 205 + 18;
  let top = 12;
  const sections = [];
  for (let offset = 0; offset < groups.length; offset += columns) {
    const row = groups.slice(offset, offset + columns);
    const height = Math.max(...row.map(([, names]) => names.length)) * 57 + 40;
    row.forEach(([group, names], column) => {
      const left = 10 + column * 205;
      sections.push({ group, left, top, height });
      names.forEach((name, index) => {
        positions.set(name, { x: left + 96, y: top + 58 + index * 57, group });
      });
    });
    top += height + 12;
  }
  return { width, height: top, positions, sections };
}

function marker(type) {
  const node = svgElement("marker", {
    id: `arrow-${type}`, viewBox: "0 0 10 10", markerWidth: 7, markerHeight: 7,
    refX: 9, refY: 5, orient: "auto-start-reverse",
  });
  node.append(svgElement("path", { d: "M0 0 L10 5 L0 10 Z", class: `marker ${type}` }));
  return node;
}

function edgePath(start, end, paired) {
  const { x, y } = start;
  if (start === end) {
    return `M${x + 70} ${y - 9} C${x + 111} ${y - 47}, ${x + 111} ${y + 43}, ${x + 70} ${y + 9}`;
  }
  const dx = end.x - x;
  const dy = end.y - y;
  const scale = Math.min(74 / Math.abs(dx), 19 / Math.abs(dy));
  const length = Math.hypot(dx, dy);
  const bend = paired ? 35 : 0;
  const cx = (x + end.x) / 2 - dy * bend / length;
  const crossColumnLift = Math.abs(dx) > 240 ? (Math.min(y, end.y) < 90 ? 80 : -80) : 0;
  const cy = (y + end.y) / 2 + dx * bend / length + crossColumnLift;
  return `M${x + dx * scale} ${y + dy * scale} Q${cx} ${cy} ${end.x - dx * scale} ${end.y - dy * scale}`;
}

function drawGraph(graph, events) {
  const container = document.getElementById("graph");
  const { modules, edges } = graph ?? { modules: [], edges: [] };
  showText("graph-count", `${modules.length} modül · ${edges.length} bağımlılık`);
  if (!modules.length) {
    container.replaceChildren(element("p", "Bu commit için çizilecek modül yok.", "empty"));
    return;
  }

  const active = events.filter(event => event.status !== "resolved");
  const forbidden = new Set(active.filter(event => event.violation_id.includes("|forbidden|"))
    .map(event => JSON.stringify(event.modules)));
  const cycles = active.filter(event => event.violation_id.includes("|scc|"))
    .map(event => new Set(event.modules));
  const edgeKeys = new Set(edges.map(edge => JSON.stringify(edge)));
  const { width, height, positions, sections } = graphLayout(modules);
  const svg = svgElement("svg", { width, height, role: "img", "aria-label": "Yönlü modül bağımlılıkları" });
  const definitions = svgElement("defs", {});
  definitions.append(...["normal", "cycle", "forbidden"].map(marker));
  svg.append(definitions);

  for (const section of sections) {
    svg.append(
      svgElement("rect", { x: section.left, y: section.top, width: 192, height: section.height, rx: 8, class: "group-bg" }),
      svgElement("text", { x: section.left + 13, y: section.top + 23, class: "group-label" }, shorten(section.group, 24)),
    );
  }
  for (const [source, target] of edges) {
    let type = "normal";
    if (forbidden.has(JSON.stringify([source, target]))) type = "forbidden";
    else if (cycles.some(group => group.has(source) && group.has(target))) type = "cycle";
    const paired = edgeKeys.has(JSON.stringify([target, source]));
    const edge = svgElement("path", {
      class: `edge ${type}`, d: edgePath(positions.get(source), positions.get(target), paired),
      "marker-end": `url(#arrow-${type})`,
    });
    edge.append(svgElement("title", {}, `${source} → ${target}`));
    svg.append(edge);
  }
  for (const [name, position] of positions) {
    const { x, y, group } = position;
    const label = name === group ? name.split(".").at(-1) : name.slice(group.length + 1);
    const nodeClass = cycles.some(cycle => cycle.has(name)) ? "graph-node cycle" : "graph-node";
    const node = svgElement("g", { class: nodeClass });
    node.append(
      svgElement("title", {}, name),
      svgElement("rect", { x: x - 69, y: y - 16, width: 138, height: 32, rx: 6 }),
      svgElement("text", { x, y: y + 4, "text-anchor": "middle" }, shorten(label, 18)),
    );
    svg.append(node);
  }
  container.replaceChildren(svg);
}

const eventGroups = groupBy(data.events, event => event.commit_sha);
const warningGroups = groupBy(data.warnings, warning => warning.commit_sha);
const coverageByCommit = new Map(data.coverage.map(entry => [entry.commit_sha, entry]));

function drawTimeline(index) {
  const track = document.getElementById("commit-track");
  const size = Math.min(9, data.commits.length);
  document.getElementById("timeline").hidden = !size;
  if (!size) return;

  const start = Math.max(0, Math.min(index - 4, data.commits.length - size));
  showText("timeline-range", `${start + 1}–${start + size} / ${data.commits.length} commit`);
  const buttons = data.commits.slice(start, start + size).map((commit, offset) => {
    const position = start + offset;
    const changes = (eventGroups.get(commit.sha) ?? []).filter(event => event.status !== "ongoing");
    const button = element("button", undefined, "commit-step");
    button.type = "button";
    button.dataset.index = position;
    button.setAttribute("aria-pressed", position === index ? "true" : "false");
    if (commit.active_count) button.classList.add("has-violations");
    button.append(element("strong", `Commit ${position + 1}`), element("span", `${commit.active_count} aktif`));
    if (changes.length) {
      const summary = changes.map(event => `${event.rule_id} ${statusLabels[event.status].toLocaleLowerCase("tr")}`);
      button.append(element("small", summary.join(", ")));
    }
    button.addEventListener("click", () => {
      commitSelect.selectedIndex = position;
      showCommit();
      track.querySelector(`[data-index="${position}"]`).focus();
    });
    return button;
  });
  track.replaceChildren(...buttons);
  const selected = buttons[index - start];
  track.scrollLeft = selected.offsetLeft - buttons[0].offsetLeft - (track.clientWidth - selected.offsetWidth) / 2;
}

function showCommit() {
  const commit = data.commits[commitSelect.selectedIndex];
  const coverage = coverageByCommit.get(commit?.sha);
  const events = eventGroups.get(commit?.sha) ?? [];
  const warnings = warningGroups.get(commit?.sha) ?? [];
  showText("commit-time", commit ? commit.committed_at.replace("T", " ") : "İncelenecek commit yok.");
  showText("commit-coverage", coverage ? `Katman kapsamı ${coverage.matched_modules}/${coverage.total_modules}` : "");
  showText("commit-active", commit ? `Aktif ihlal ${commit.active_count}` : "");
  const unmatched = coverage?.unmatched_modules ?? [];
  document.getElementById("commit-unmatched").hidden = !unmatched.length;
  showText("commit-unmatched", `Katmansız modüller: ${unmatched.join(", ")}`);
  showText("event-count", `${events.length} olay`);
  const cards = events.map(eventCard);
  const newest = events.findIndex(event => event.status === "new" || event.status === "reopened");
  if (newest >= 0) cards[newest].open = true;
  document.getElementById("events").replaceChildren(...(cards.length
    ? cards : [element("p", "Bu commit’te ihlal olayı yok.", "empty")]));
  document.getElementById("warning-panel").hidden = !warnings.length;
  document.getElementById("warnings").replaceChildren(...warnings.map(warning => element("li", warning.message)));
  drawGraph(commit ? data.graphs[commit.sha] : undefined, events);
  drawTimeline(commitSelect.selectedIndex);
}

showText("repository", `${data.repository || "Git deposu"} · ${data.history_complete ? "Tam geçmiş" : "Eksik geçmiş"}`);
showText("metric-commits", data.commits.length);
showText("metric-events", data.events.length);
showText("metric-active", data.commits.at(-1)?.active_count ?? 0);
for (const [index, commit] of data.commits.entries()) {
  const message = commit.message.split("\n")[0] || "İsimsiz commit";
  commitSelect.append(element("option", `${index + 1}. ${commit.sha.slice(0, 7)} · ${shorten(message, 64)}`));
}
commitSelect.disabled = !data.commits.length;
commitSelect.selectedIndex = data.commits.reduce(
  (best, commit, index) => best < 0 || commit.active_count >= data.commits[best].active_count ? index : best, -1,
);
commitSelect.addEventListener("change", showCommit);
showCommit();
