/* AgentFlow frontend: template picker, live polling, markdown-lite rendering,
   canvas metrics chart, history, toasts. Vanilla JS — no build step. */
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];

let META = null, selectedTpl = "research", currentRunId = null, pollTimer = null, lastLogCount = 0;

function toast(msg) {
  const t = $("#toast"); t.textContent = msg; t.classList.add("show");
  clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), 3400);
}
function esc(s) { return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }

/* Tiny markdown renderer for the agent draft (headings, bold, lists, code). */
function md(src) {
  const lines = esc(src).split("\n"); let html = "", inList = false;
  const inline = s => s.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/`([^`]+)`/g, "<code>$1</code>");
  for (const raw of lines) {
    const l = raw.trim();
    if (l.startsWith("### ")) { if (inList) { html += "</ul>"; inList = false; } html += `<h3>${inline(l.slice(4))}</h3>`; }
    else if (l.startsWith("## ")) { if (inList) { html += "</ul>"; inList = false; } html += `<h2>${inline(l.slice(3))}</h2>`; }
    else if (l.startsWith("# ")) { if (inList) { html += "</ul>"; inList = false; } html += `<h1>${inline(l.slice(2))}</h1>`; }
    else if (l.startsWith("- ") || /^\d+\.\s/.test(l)) { if (!inList) { html += "<ul>"; inList = true; } html += `<li>${inline(l.replace(/^-\s/,"").replace(/^\d+\.\s/,""))}</li>`; }
    else if (l === "---") { if (inList) { html += "</ul>"; inList = false; } html += "<hr>"; }
    else if (l) { if (inList) { html += "</ul>"; inList = false; } html += `<p>${inline(l)}</p>`; }
    else if (inList) { html += "</ul>"; inList = false; }
  }
  if (inList) html += "</ul>";
  return html;
}

/* counters */
function animateCounters() {
  // ?static=1: jump straight to final values (used for screenshot/PDF captures)
  if (location.search.includes("static")) {
    $$(".kpi-n[data-count]").forEach(el => el.textContent = el.dataset.count);
    return;
  }
  $$(".kpi-n[data-count]").forEach(el => {
    const target = +el.dataset.count, t0 = performance.now();
    (function tick(t) { const p = Math.min(1, (t - t0) / 900); el.textContent = Math.round(target * p); if (p < 1) requestAnimationFrame(tick); })(t0);
  });
}

/* boot */
async function boot() {
  const res = await fetch("/api/meta"); META = await res.json();
  renderTemplates(); renderAgents(); renderSideAgents(); animateCounters();
  await loadHistory();
}
function renderTemplates() {
  $("#templates").innerHTML = META.templates.map(t => `
    <button class="tpl ${t.id === selectedTpl ? "sel" : ""}" data-tpl="${t.id}" role="radio" aria-checked="${t.id === selectedTpl}">
      <span class="ic">${t.icon}</span><h3>${esc(t.label)}</h3><p>${esc(t.desc)}</p></button>`).join("");
  $$(".tpl").forEach(b => b.addEventListener("click", () => { selectedTpl = b.dataset.tpl; renderTemplates(); }));
}
function renderAgents(state = null) {
  const order = META.agents.map(a => a.id);
  $("#agentGrid").innerHTML = META.agents.map((a, i) => {
    const st = state?.agents?.[a.id]?.status || "idle";
    const ms = state?.agents?.[a.id]?.ms || 0;
    const label = st === "done" ? "✓ Done" : st === "running" ? "● Working…" : (state?.status === "awaiting_approval" && a.id === "executor") ? "⏸ You approve" : "Idle";
    const gate = a.id === "executor" && state?.status === "awaiting_approval" ? " gate" : "";
    return `<div class="agent ${st}${gate}" style="--c:${a.color}">
      <span class="ic">${a.icon}</span><h3>${esc(a.name)}</h3><span class="role">${esc(a.role)}${i < order.length - 1 ? "" : ""}</span>
      <span class="st">${label}</span><span class="ms">${ms ? ms + " ms" : "&nbsp;"}</span></div>`;
  }).join("");
}
function renderSideAgents() {
  $("#sideAgents").innerHTML = META.agents.map(a =>
    `<div class="side-agent"><i style="background:${a.color}"></i><span><b>${a.icon} ${esc(a.name)}</b> · ${esc(a.role)}</span></div>`).join("");
}

/* run lifecycle */
async function startRun() {
  const goal = $("#goal").value.trim(); $("#formErr").textContent = "";
  if (goal.length < 12) { $("#formErr").textContent = "Please describe your goal in a little more detail."; return; }
  $("#runBtn").disabled = true; $("#runBtn").textContent = "⏳ Starting…";
  try {
    const res = await fetch("/api/run", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ template: selectedTpl, goal, audience: $("#audience").value, tone: $("#tone").value, complexity: +$("#complexity").value }) });
    const run = await res.json();
    if (!res.ok) throw new Error(run.error || "Could not start run");
    currentRunId = run.id; lastLogCount = 0; $("#log").innerHTML = "";
    $("#approveBtn").disabled = true; $("#downloadBtn").disabled = true;
    stopPolling(); pollTimer = setInterval(() => pollRun(false), 700);
    await pollRun(true);
    document.querySelector("#pipeline").scrollIntoView({ behavior: "smooth" });
    toast(`🚀 Workflow ${run.id} started — ${run.template_label}`);
  } catch (e) { toast("⚠️ " + e.message); }
  finally { $("#runBtn").disabled = false; $("#runBtn").textContent = "🚀 Run workflow"; }
}
async function pollRun(first = false) {
  if (!currentRunId) return;
  const run = await (await fetch(`/api/runs/${currentRunId}`)).json();
  renderRun(run);
  if (["awaiting_approval", "completed", "failed"].includes(run.status) && !first) { stopPolling(); loadHistory(); }
}
function stopPolling() { if (pollTimer) { clearInterval(pollTimer); pollTimer = null; } }

function renderRun(run) {
  $("#runStatus").textContent =
    run.status === "running" ? `Running workflow ${run.id} — ${run.template_label}…` :
    run.status === "awaiting_approval" ? `⏸️ Draft ready (score ${run.score}/100) — awaiting your approval.` :
    run.status === "completed" ? `✅ Completed — final deliverable ready (${run.id}).` :
    run.status === "failed" ? `❌ Failed (${run.id}).` : run.status;
  $("#progressBar").style.width = run.progress + "%";
  $("#progressTxt").textContent = run.progress + "%";
  renderAgents(run);
  const logEl = $("#log");
  const fresh = run.logs.slice(lastLogCount);
  if (fresh.length) { logEl.innerHTML += fresh.map(esc).join("\n") + "\n"; lastLogCount = run.logs.length; logEl.scrollTop = logEl.scrollHeight; }
  $("#approveBtn").disabled = run.status !== "awaiting_approval";
  $("#downloadBtn").disabled = run.status !== "completed";
  renderOutputs(run); drawChart(run); renderScore(run);
}

function renderOutputs(run) {
  const final = run.final || run.data?.writer?.draft;
  $("#resultPane").className = final ? "doc" : "empty";
  $("#resultPane").innerHTML = final ? md(final) : "Run a workflow and approve it — the final deliverable will appear here, nicely formatted.";
  const outs = Object.entries(run.agents || {}).filter(([, a]) => a.output);
  $("#agentOutputs").className = outs.length ? "" : "empty";
  $("#agentOutputs").innerHTML = outs.length ? outs.map(([id, a]) =>
    `<div class="agent-out"><h3>${a.icon} ${esc(a.name)} <small style="color:var(--mut)">· ${esc(a.role)} · ${a.ms} ms</small></h3><pre>${esc(JSON.stringify(a.output, null, 2))}</pre></div>`).join("")
    : "Per-agent structured outputs will appear here.";
  const v = run.data?.verifier;
  $("#verifyPane").className = v ? "" : "empty";
  $("#verifyPane").innerHTML = v ? `<p style="color:var(--mut)">Shield · score <b style="color:#fff">${v.score}/100</b> · verdict <b>${esc(v.verdict)}</b></p>` +
    v.checks.map(c => `<div class="check"><span>${c.passed ? "✅" : "❌"}</span><div><b style="margin:0">${esc(c.check)}</b><br><small style="color:var(--mut)">${esc(c.detail)}</small></div><b class="${c.passed ? "pass" : "fail"}">${c.passed ? "PASS" : "FAIL"}</b></div>`).join("")
    : "Shield's quality checks will appear here.";
}
function renderScore(run) {
  const ring = $("#scoreRing"); const s = run.score;
  ring.style.setProperty("--p", s ?? 0);
  ring.textContent = s ?? "–";
  $("#scoreNote").textContent = s == null ? "No run yet." : s >= 70 ? `Verdict: PASS — ready for your approval.` : `Verdict: NEEDS WORK — review carefully.`;
}
function drawChart(run) {
  const cv = $("#msChart"); if (!cv || !run.agents) return;
  const ctx = cv.getContext("2d"), W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  const rows = META.agents.map(a => ({ name: a.name, ms: run.agents[a.id]?.ms || 0, color: a.color }));
  const max = Math.max(10, ...rows.map(r => r.ms)), bw = (W - 40) / rows.length;
  rows.forEach((r, i) => {
    const h = (r.ms / max) * (H - 70), x = 20 + i * bw + 8, y = H - 38 - h;
    ctx.fillStyle = r.color; ctx.beginPath(); ctx.roundRect(x, y, bw - 22, Math.max(h, 2), 8); ctx.fill();
    ctx.fillStyle = "#e2e8f0"; ctx.font = "bold 12px Segoe UI"; ctx.textAlign = "center";
    ctx.fillText(r.ms ? r.ms + "ms" : "–", x + (bw - 22) / 2, y - 7);
    ctx.fillStyle = "#94a3b8"; ctx.font = "12px Segoe UI"; ctx.fillText(r.name, x + (bw - 22) / 2, H - 14);
  });
}

/* approve / download */
async function approve() {
  if (!currentRunId) return;
  $("#approveBtn").disabled = true;
  const run = await (await fetch(`/api/runs/${currentRunId}/approve`, { method: "POST" })).json();
  renderRun(run); toast("✅ Approved — Bolt is packaging your deliverable…");
  stopPolling(); pollTimer = setInterval(() => pollRun(false), 700);
}
function download() { if (currentRunId) window.open(`/api/runs/${currentRunId}/download`, "_blank"); }

/* history */
async function loadHistory() {
  try {
    const runs = await (await fetch("/api/runs")).json();
    $("#kpiRuns").textContent = runs.length;
    $("#historyList").className = runs.length ? "" : "empty";
    $("#historyList").innerHTML = runs.length ? runs.map(r => `
      <div class="hist-row"><span>${esc(r.template_label)}</span>
      <span><small>${esc(r.goal)}</small><small>${esc(r.created)} · ${esc(r.audience)} · ${esc(r.tone)}</small></span>
      <span class="hist-score">${r.score ?? "–"}</span>
      <span class="badge b-${esc(r.status)}">${esc(r.status.replaceAll("_", " "))}</span></div>`).join("")
      : "No runs yet — yours will be saved here (SQLite) and survive restarts.";
  } catch { /* server starting */ }
}

/* events */
$("#runBtn").addEventListener("click", startRun);
$("#exampleBtn").addEventListener("click", () => {
  const t = META.templates.find(x => x.id === selectedTpl) || META.templates[0];
  $("#goal").value = t.example; toast("✨ Example loaded — press Run workflow.");
});
$("#complexity").addEventListener("input", e => $("#cxVal").textContent = `${e.target.value}/5`);
$("#approveBtn").addEventListener("click", approve);
$("#downloadBtn").addEventListener("click", download);
$("#refreshHist").addEventListener("click", loadHistory);
$("#clearLog").addEventListener("click", () => { $("#log").innerHTML = ""; lastLogCount = 0; });
$("#menuBtn").addEventListener("click", () => $("#sidebar").classList.toggle("open"));
$$(".tab").forEach(tab => tab.addEventListener("click", () => {
  $$(".tab").forEach(t => t.classList.remove("active")); tab.classList.add("active");
  $$(".tabpane").forEach(p => p.classList.add("hidden"));
  $("#tab-" + tab.dataset.tab).classList.remove("hidden");
}));
$$(".side-link").forEach(a => a.addEventListener("click", () => {
  $$(".side-link").forEach(x => x.classList.remove("active")); a.classList.add("active");
  $("#sidebar").classList.remove("open");
}));

boot().catch(e => toast("⚠️ Failed to load: " + e.message));
