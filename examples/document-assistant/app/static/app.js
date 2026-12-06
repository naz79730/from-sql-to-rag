/* Document Assistant — vanilla JavaScript client for the REST API (no build step). */
"use strict";

const API = (window.APP_CONFIG && window.APP_CONFIG.apiBase) || "";
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const state = { collections: [], collectionFilter: null, docOffset: 0, docQuery: "", editingId: null };

// ------------------------------------------------------------------ API helper
class ApiError extends Error {
  constructor(status, body) {
    const e = (body && body.error) || {};
    super(e.message || `Request failed (${status})`);
    this.status = status; this.code = e.code; this.details = e.details || [];
  }
}

async function api(path, { method = "GET", body } = {}) {
  let res;
  try {
    res = await fetch(API + path, {
      method,
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, { error: { message: "The server cannot be reached." } });
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}

// ------------------------------------------------------------------ utilities
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtNum = (n) => Number(n).toLocaleString("en-US");
function ago(iso) {
  const s = (Date.now() - new Date(iso)) / 1000;
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.floor(s / 60)} min ago`;
  if (s < 86400) return `${Math.floor(s / 3600)} h ago`;
  return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
}
function toast(msg, kind = "ok") {
  const t = document.createElement("div");
  t.className = `toast ${kind}`;
  t.textContent = msg;
  $("#toasts").append(t);
  setTimeout(() => t.remove(), kind === "error" ? 6000 : 3500);
}
function confirmDialog(title, text) {
  const d = $("#confirm-dialog");
  $("#confirm-title").textContent = title;
  $("#confirm-text").textContent = text;
  d.showModal();
  return new Promise((resolve) => d.addEventListener("close", () => resolve(d.returnValue === "ok"), { once: true }));
}

// ------------------------------------------------------------------ navigation
function show(view) {
  $$(".tabs button").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
  $$(".view").forEach((v) => v.classList.toggle("active", v.id === `view-${view}`));
  history.replaceState(null, "", `#${view}`);
  if (view === "documents") loadDocuments();
  if (view === "history") loadHistory();
  if (view === "ask") $("#question").focus();
}
$$(".tabs button").forEach((b) => b.addEventListener("click", () => show(b.dataset.view)));

// ------------------------------------------------------------------ status + collections
async function loadStatus() {
  const el = $("#status");
  try {
    const h = await api("/api/health");
    el.className = "status ok";
    $("#status-text").textContent = `PostgreSQL ${h.database.postgres} · pgvector ${h.database.pgvector} · ${h.models.llm.split("/").pop()}`;
    el.title = `Embeddings: ${h.models.embeddings}\nLanguage model: ${h.models.llm}`;
  } catch (e) {
    el.className = "status bad";
    $("#status-text").textContent = "Backend offline";
  }
}

async function loadCollections() {
  state.collections = await api("/api/collections");
  const opts = state.collections.map((c) => `<option value="${c.id}">${esc(c.name)}</option>`).join("");
  $("#ask-collection").innerHTML = `<option value="">All collections</option>${opts}`;
  $("#doc-form [name=collection_id]").innerHTML = opts;
  const total = state.collections.reduce((n, c) => n + c.document_count, 0);
  $("#collection-list").innerHTML =
    `<div class="coll ${state.collectionFilter ? "" : "active"}" data-id=""><span class="name">All documents</span><span class="count">${total}</span></div>` +
    state.collections.map((c) => `
      <div class="coll ${state.collectionFilter === c.id ? "active" : ""}" data-id="${c.id}" title="${esc(c.description)}">
        <span class="name">${esc(c.name)}</span><span class="count">${c.document_count}</span>
        <button class="icon-btn del" data-del="${c.id}" aria-label="Delete collection">✕</button>
      </div>`).join("");
}

$("#collection-list").addEventListener("click", async (ev) => {
  const del = ev.target.closest("[data-del]");
  if (del) {
    ev.stopPropagation();
    const c = state.collections.find((x) => x.id === +del.dataset.del);
    if (!(await confirmDialog("Delete collection?", `"${c.name}" will be deleted. This only works when it has no documents.`))) return;
    try {
      await api(`/api/collections/${c.id}`, { method: "DELETE" });
      if (state.collectionFilter === c.id) state.collectionFilter = null;
      toast("Collection deleted");
      await loadCollections(); loadDocuments();
    } catch (e) { toast(e.message, "error"); }
    return;
  }
  const row = ev.target.closest(".coll");
  if (!row) return;
  state.collectionFilter = row.dataset.id ? +row.dataset.id : null;
  state.docOffset = 0;
  await loadCollections();
  loadDocuments();
});

$("#collection-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const input = $("#collection-name");
  $("#collection-error").textContent = "";
  input.classList.remove("invalid");
  try {
    await api("/api/collections", { method: "POST", body: { name: input.value } });
    input.value = "";
    toast("Collection created");
    loadCollections();
  } catch (e) {
    input.classList.add("invalid");
    $("#collection-error").textContent = e.details[0] ? `${e.details[0].field}: ${e.details[0].problem}` : e.message;
  }
});

// ------------------------------------------------------------------ ASK
const thread = $("#thread");
const answers = new Map();  // question id → answer object

function renderAnswerText(text) {
  return esc(text).replace(/\[(\d+)\]/g, '<button class="cite" data-n="$1" title="Show source $1">$1</button>')
    .replace(/\n/g, "<br>");
}

function renderSources(a) {
  answers.set(a.id, a);
  $$(".msg.a").forEach((m) => m.classList.toggle("selected", +m.dataset.id === a.id));
  const cited = a.sources.filter((s) => s.cited).length;
  $("#sources-meta").textContent = a.sources.length
    ? `${a.sources.length} retrieved · ${cited} cited`
    : "No passages found";
  $("#sources-list").innerHTML = a.sources.length ? a.sources.map((s) => `
    <article class="source ${s.cited ? "cited" : ""}" data-n="${s.rank}">
      <div class="source-head">
        <span class="n">${s.rank}</span><b title="${esc(s.title)}">${esc(s.title)}</b>
        ${s.cited ? '<span class="badge blue-soft">cited</span>' : '<span class="badge gray-soft">not used</span>'}
      </div>
      <p>${esc(s.excerpt)}</p>
      ${s.similarity == null ? "" : `<div class="score-row"><div class="scorebar"><i style="width:${Math.max(4, s.similarity * 100)}%"></i></div>
        <span title="cosine similarity between the question and this passage">similarity ${s.similarity.toFixed(2)}</span></div>`}
    </article>`).join("")
    : '<p class="placeholder">The search returned no passages, so the model was not asked.</p>';
}

function addQuestionBubble(text) {
  $("#ask-empty")?.remove();
  thread.insertAdjacentHTML("beforeend", `<div class="msg q"><div class="bubble">${esc(text)}</div></div>`);
}

function addAnswerBubble(a) {
  const cls = a.refused ? "refused" : "";
  const cited = a.sources.filter((s) => s.cited).length;
  thread.insertAdjacentHTML("beforeend", `
    <div class="msg a ${cls}" data-id="${a.id}">
      <div class="avatar">AI</div>
      <div class="body">
        <div class="bubble">${renderAnswerText(a.answer)}</div>
        <div class="meta">
          ${a.refused ? '<span class="badge amber-soft">Not in the documents</span>' : `<span>${cited} source${cited === 1 ? "" : "s"} cited</span>`}
          <span>${(a.latency_ms / 1000).toFixed(1)} s</span><span>${esc(a.llm_model)}</span>
        </div>
      </div>
    </div>`);
  renderSources(a);
  thread.lastElementChild.scrollIntoView({ behavior: "smooth", block: "end" });
}

thread.addEventListener("click", (ev) => {
  const msg = ev.target.closest(".msg.a[data-id]");
  if (!msg) return;
  renderSources(answers.get(+msg.dataset.id));
  const cite = ev.target.closest(".cite");
  if (cite) {
    const card = $(`.source[data-n="${cite.dataset.n}"]`);
    if (card) {
      card.scrollIntoView({ behavior: "smooth", block: "nearest" });
      card.classList.add("flash", "open");
      setTimeout(() => card.classList.remove("flash"), 1400);
    }
  }
});
$("#sources-list").addEventListener("click", (ev) => ev.target.closest(".source")?.classList.toggle("open"));

async function ask(question) {
  question = question.trim();
  if (question.length < 3) { toast("Please type a longer question.", "error"); return; }
  addQuestionBubble(question);
  const btn = $("#ask-btn");
  btn.disabled = true;
  thread.insertAdjacentHTML("beforeend", `<div class="msg a pending"><div class="avatar">AI</div>
    <div class="thinking"><span class="pulse"><i></i><i></i><i></i></span><span id="step">Searching passages…</span></div></div>`);
  thread.lastElementChild.scrollIntoView({ behavior: "smooth", block: "end" });
  const stepTimer = setTimeout(() => { const s = $("#step"); if (s) s.textContent = "Writing the answer…"; }, 900);
  try {
    const body = { question, k: +$("#ask-k").value };
    if ($("#ask-collection").value) body.collection_id = +$("#ask-collection").value;
    const a = await api("/api/ask", { method: "POST", body });
    $(".msg.pending")?.remove();
    addAnswerBubble(a);
  } catch (e) {
    $(".msg.pending")?.remove();
    thread.insertAdjacentHTML("beforeend", `<div class="msg a error"><div class="avatar">!</div><div class="body">
      <div class="bubble">${esc(e.message)}</div><div class="meta"><span>HTTP ${e.status || "—"} · ${esc(e.code || "network")}</span></div></div></div>`);
  } finally {
    clearTimeout(stepTimer);
    btn.disabled = false;
  }
}

const q = $("#question");
q.addEventListener("input", () => { q.style.height = "auto"; q.style.height = q.scrollHeight + "px"; });
q.addEventListener("keydown", (ev) => {
  if (ev.key === "Enter" && !ev.shiftKey) { ev.preventDefault(); $("#ask-form").requestSubmit(); }
});
$("#ask-form").addEventListener("submit", (ev) => {
  ev.preventDefault();
  if ($("#ask-btn").disabled) return;
  const text = q.value; q.value = ""; q.style.height = "auto";
  ask(text);
});
$("#examples").addEventListener("click", (ev) => { const c = ev.target.closest(".chip"); if (c) ask(c.textContent); });

// ------------------------------------------------------------------ DOCUMENTS
const PAGE = 10;

async function loadDocuments() {
  const params = new URLSearchParams({ limit: PAGE, offset: state.docOffset });
  if (state.collectionFilter) params.set("collection_id", state.collectionFilter);
  if (state.docQuery.length >= 2) params.set("q", state.docQuery);
  const coll = state.collections.find((c) => c.id === state.collectionFilter);
  $("#docs-title").textContent = coll ? coll.name : "All documents";
  let page;
  try { page = await api(`/api/documents?${params}`); } catch (e) { toast(e.message, "error"); return; }
  $("#docs-sub").textContent = `${page.total} document${page.total === 1 ? "" : "s"}` +
    (state.docQuery ? ` matching “${state.docQuery}”` : "");
  $("#doc-table tbody").innerHTML = page.items.map((d) => `
    <tr data-id="${d.id}">
      <td class="title-cell"><b>${esc(d.title)}</b><small>${esc(d.source || "")}</small></td>
      <td>${esc(d.collection_name)}</td>
      <td class="num">${fmtNum(d.chars)}</td>
      <td>${d.chunk_count ? `<span class="badge green-soft">${d.chunk_count} chunk${d.chunk_count === 1 ? "" : "s"}</span>` : '<span class="badge amber-soft">not indexed</span>'}</td>
      <td class="muted small">${ago(d.updated_at)}</td>
      <td><div class="row-actions">
        ${d.chunk_count ? "" : '<button class="btn sm" data-act="index">Index</button>'}
        <button class="btn sm" data-act="edit">Edit</button>
        <button class="btn sm" data-act="delete">Delete</button>
      </div></td>
    </tr>`).join("");
  $("#doc-empty").hidden = page.items.length > 0;
  const from = page.total ? page.offset + 1 : 0, to = page.offset + page.items.length;
  $("#doc-pager").innerHTML = page.total > PAGE ? `
    <span>${from}–${to} of ${page.total}</span>
    <button class="btn sm" data-page="-1" ${page.offset === 0 ? "disabled" : ""}>Previous</button>
    <button class="btn sm" data-page="1" ${to >= page.total ? "disabled" : ""}>Next</button>` : "";
}

$("#doc-pager").addEventListener("click", (ev) => {
  const b = ev.target.closest("[data-page]");
  if (!b) return;
  state.docOffset = Math.max(0, state.docOffset + PAGE * +b.dataset.page);
  loadDocuments();
});

let filterTimer;
$("#doc-filter").addEventListener("input", (ev) => {
  clearTimeout(filterTimer);
  filterTimer = setTimeout(() => { state.docQuery = ev.target.value.trim(); state.docOffset = 0; loadDocuments(); }, 250);
});

$("#doc-table").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("[data-act]");
  if (!btn) return;
  const id = +btn.closest("tr").dataset.id;
  if (btn.dataset.act === "edit") return openEditor(id);
  if (btn.dataset.act === "index") {
    btn.disabled = true;
    try { const r = await api(`/api/documents/${id}/index`, { method: "POST" }); toast(`Indexed: ${r.chunks} chunks`); }
    catch (e) { toast(e.message, "error"); }
    return loadDocuments();
  }
  if (btn.dataset.act === "delete") {
    const title = btn.closest("tr").querySelector("b").textContent;
    if (!(await confirmDialog("Delete document?", `"${title}" and its indexed passages will be deleted permanently.`))) return;
    try { await api(`/api/documents/${id}`, { method: "DELETE" }); toast("Document deleted"); }
    catch (e) { toast(e.message, "error"); }
    await loadCollections(); loadDocuments();
  }
});

$("#index-all").addEventListener("click", async (ev) => {
  const btn = ev.currentTarget;
  btn.disabled = true; btn.textContent = "Indexing…";
  try {
    const qs = state.collectionFilter ? `?collection_id=${state.collectionFilter}` : "";
    const r = await api(`/api/index${qs}`, { method: "POST" });
    toast(r.documents.length ? `Indexed ${r.documents.length} document(s), ${r.chunks} chunks` : "Everything is already indexed");
  } catch (e) { toast(e.message, "error"); }
  btn.disabled = false; btn.textContent = "Index all";
  loadDocuments();
});

// editor dialog
const dlg = $("#doc-dialog"), form = $("#doc-form");
function clearErrors() {
  $$(".field-error", form).forEach((e) => (e.textContent = ""));
  $$(".invalid", form).forEach((e) => e.classList.remove("invalid"));
  $("#doc-form-error").textContent = "";
}
// typing in a field clears its old error message
form.addEventListener("input", (ev) => {
  const field = ev.target.name;
  if (!field) return;
  ev.target.classList.remove("invalid");
  const slot = $(`.field-error[data-for="${field}"]`, form);
  if (slot) slot.textContent = "";
});
async function openEditor(id = null) {
  clearErrors();
  form.reset();
  state.editingId = id;
  $("#doc-dialog-title").textContent = id ? "Edit document" : "New document";
  if (id) {
    const d = await api(`/api/documents/${id}`);
    form.elements.collection_id.value = d.collection_id;
    form.elements.title.value = d.title;
    form.elements.source.value = d.source || "";
    form.elements.content.value = d.content;
  } else if (state.collectionFilter) {
    form.elements.collection_id.value = state.collectionFilter;
  }
  dlg.showModal();
  form.elements.title.focus();
}
$("#new-doc").addEventListener("click", () => openEditor());
$$("[data-close]", dlg).forEach((b) => b.addEventListener("click", () => dlg.close()));

form.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  clearErrors();
  const body = {
    collection_id: +form.elements.collection_id.value,
    title: form.elements.title.value,
    source: form.elements.source.value.trim() || null,
    content: form.elements.content.value,
  };
  const save = $("#doc-save");
  save.disabled = true;
  try {
    const id = state.editingId;
    const d = await api(id ? `/api/documents/${id}` : "/api/documents", { method: id ? "PUT" : "POST", body });
    if (form.elements.index.checked) {
      try { await api(`/api/documents/${d.id}/index`, { method: "POST" }); }
      catch (e) { toast(`Saved, but not indexed: ${e.message}`, "error"); }
    }
    dlg.close();
    toast(id ? "Document updated" : "Document created");
    await loadCollections(); loadDocuments();
  } catch (e) {
    // Show the API's validation messages next to the fields they belong to.
    if (e.details.length) {
      e.details.forEach(({ field, problem }) => {
        const slot = $(`.field-error[data-for="${field}"]`, form);
        if (slot) { slot.textContent = problem; form.elements[field]?.classList.add("invalid"); }
        else $("#doc-form-error").textContent = `${field}: ${problem}`;
      });
    } else {
      $("#doc-form-error").textContent = e.message;
    }
  } finally {
    save.disabled = false;
  }
});

// ------------------------------------------------------------------ SEARCH LAB
async function runLab(query) {
  $("#lab-q").value = query;
  const cols = $$(".lab-col");
  cols.forEach((c) => ($(".lab-results", c).innerHTML = '<div class="nores">Searching…</div>'));
  await Promise.all(cols.map(async (col) => {
    const mode = col.dataset.mode;
    const box = $(".lab-results", col);
    try {
      const r = await api(`/api/search?${new URLSearchParams({ q: query, mode, k: 5 })}`);
      box.innerHTML = r.hits.length ? r.hits.map((h, i) => `
        <div class="hit">
          <div class="hit-head"><span class="rank">${i + 1}</span><b>${esc(h.title)}</b><span class="score" title="${mode === "keyword" ? "ts_rank" : mode === "vector" ? "cosine similarity" : "RRF score · cosine similarity"}">${mode === "hybrid" ? `${h.score.toFixed(4)} · ${h.similarity.toFixed(2)}` : h.score.toFixed(3)}</span></div>
          <p>${esc(h.content)}</p>
        </div>`).join("") : '<div class="nores">No result</div>';
    } catch (e) {
      box.innerHTML = `<div class="nores">${esc(e.message)}</div>`;
    }
  }));
}
$("#lab-form").addEventListener("submit", (ev) => { ev.preventDefault(); runLab($("#lab-q").value); });
$(".try").addEventListener("click", (ev) => { ev.preventDefault(); runLab(ev.target.textContent); });

// ------------------------------------------------------------------ HISTORY
async function loadHistory() {
  let items;
  try { items = await api("/api/questions?limit=50"); } catch (e) { toast(e.message, "error"); return; }
  $("#history-table tbody").innerHTML = items.map((h) => `
    <tr class="link-row" data-id="${h.id}">
      <td><b>${esc(h.question)}</b><div class="muted small">${esc(h.answer.slice(0, 120))}${h.answer.length > 120 ? "…" : ""}</div></td>
      <td>${h.refused ? '<span class="badge amber-soft">refused</span>' : '<span class="badge green-soft">answered</span>'}</td>
      <td class="num">${h.cited_sources}</td>
      <td class="num">${(h.latency_ms / 1000).toFixed(1)} s</td>
      <td class="muted small mono">${esc(h.llm_model)}</td>
      <td class="muted small">${ago(h.created_at)}</td>
      <td><div class="row-actions"><button class="btn sm" data-del="${h.id}">Delete</button></div></td>
    </tr>`).join("");
  $("#history-empty").hidden = items.length > 0;
}
$("#history-table").addEventListener("click", async (ev) => {
  const del = ev.target.closest("[data-del]");
  if (del) {
    ev.stopPropagation();
    try { await api(`/api/questions/${del.dataset.del}`, { method: "DELETE" }); toast("Removed from history"); }
    catch (e) { toast(e.message, "error"); }
    return loadHistory();
  }
  const row = ev.target.closest("tr[data-id]");
  if (!row) return;
  const a = await api(`/api/questions/${row.dataset.id}`);
  show("ask");
  addQuestionBubble(a.question);
  addAnswerBubble(a);
});

// ------------------------------------------------------------------ start
(async function init() {
  const repo = window.APP_CONFIG && window.APP_CONFIG.repoUrl;
  if (repo) $("#repo-link").href = repo; else $("#repo-link").remove();
  loadStatus();
  try { await loadCollections(); } catch (e) { toast(e.message, "error"); }
  const start = location.hash.slice(1);
  show(["ask", "documents", "lab", "history"].includes(start) ? start : "ask");
})();
