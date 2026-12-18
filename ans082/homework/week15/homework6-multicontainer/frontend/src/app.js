(() => {
  "use strict";

  // --- configuration ---------------------------------------------------------
  // config.js is generated when the frontend container starts (API_BASE_URL env var).
  const cfg = window.APP_CONFIG || {};
  let base = typeof cfg.API_BASE_URL === "string" ? cfg.API_BASE_URL.trim() : "";
  if (!base || base.includes("${")) base = "http://localhost:8086"; // safe fallback
  const API = base.replace(/\/+$/, "");

  const $ = (id) => document.getElementById(id);
  let statusFilter = "all";
  let query = "";
  let seq = 0; // ignore out-of-date responses

  // --- tiny helpers ----------------------------------------------------------
  function el(tag, props = {}, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) {
      if (k === "class") node.className = v;
      else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v);
    }
    for (const c of children) node.append(c);
    return node;
  }

  function todayStr() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  function errorText(data, httpStatus) {
    if (data && typeof data.detail === "string") return data.detail;
    if (data && Array.isArray(data.detail)) {
      return data.detail
        .map((d) => {
          const field = Array.isArray(d.loc) ? d.loc[d.loc.length - 1] : "input";
          return `${field}: ${String(d.msg).replace(/^Value error, /, "")}`;
        })
        .join("; ");
    }
    return `Request failed (HTTP ${httpStatus})`;
  }

  async function api(path, options = {}) {
    const init = { ...options };
    if (init.body !== undefined) init.headers = { "Content-Type": "application/json" };
    let res;
    try {
      res = await fetch(API + path, init);
    } catch (_) {
      throw new Error(`Cannot reach the API at ${API}`);
    }
    if (res.status === 204) return null;
    let data = null;
    try { data = await res.json(); } catch (_) { /* no JSON body */ }
    if (!res.ok) throw new Error(errorText(data, res.status));
    return data;
  }

  function showBanner(text) {
    const b = $("banner");
    b.textContent = text || "";
    b.hidden = !text;
  }

  function setMsg(node, text, kind) {
    node.textContent = text || "";
    node.className = "msg" + (kind ? " " + kind : "");
  }

  // --- rendering -------------------------------------------------------------
  function renderTask(t) {
    const today = todayStr();
    const overdue = !t.completed && t.due_date && t.due_date < today;

    const check = el("input", { type: "checkbox", "aria-label": "Mark as done" });
    check.checked = !!t.completed;
    check.addEventListener("change", () => toggle(t.id, check.checked, check));

    const meta = el("div", { class: "meta" }, el("span", { class: "badge " + t.priority }, t.priority));
    if (t.due_date) {
      meta.append(el("span", { class: "due" + (overdue ? " overdue" : "") },
        (overdue ? "Overdue: " : "Due ") + t.due_date));
    }

    const body = el("div", {}, el("div", { class: "t-title" }, t.title));
    if (t.description) body.append(el("div", { class: "t-desc" }, t.description));
    body.append(meta);

    const actions = el("div", { class: "row-actions" },
      el("button", { class: "btn small", type: "button", onclick: () => openEdit(t) }, "Edit"),
      el("button", { class: "btn small danger", type: "button", onclick: () => remove(t) }, "Delete"));

    return el("li", { class: "task" + (t.completed ? " done" : "") }, check, body, actions);
  }

  function renderList(tasks) {
    const list = $("list");
    list.replaceChildren(...tasks.map(renderTask));
    $("empty").hidden = tasks.length > 0;
  }

  function renderStats(s) {
    $("n-total").textContent = s.total;
    $("n-open").textContent = s.open;
    $("n-done").textContent = s.done;
    $("n-overdue").textContent = s.overdue;
  }

  // --- data loading ----------------------------------------------------------
  async function refresh() {
    const mine = ++seq;
    const params = new URLSearchParams({ status: statusFilter });
    if (query) params.set("q", query);
    try {
      const [tasks, stats] = await Promise.all([api("/tasks?" + params), api("/stats")]);
      if (mine !== seq) return;
      renderList(tasks);
      renderStats(stats);
      showBanner("");
    } catch (err) {
      if (mine !== seq) return;
      showBanner(err.message);
    }
  }

  async function checkHealth() {
    const set = (id, state) => { $(id).className = "pill " + state; };
    try {
      const res = await fetch(API + "/health");
      let data = {};
      try { data = await res.json(); } catch (_) { /* ignore */ }
      set("st-api", "up");
      set("st-db", data.database === "up" ? "up" : "down");
    } catch (_) {
      set("st-api", "down");
      set("st-db", "down");
    }
  }

  // --- actions ---------------------------------------------------------------
  async function toggle(id, completed, checkbox) {
    try {
      await api(`/tasks/${id}`, { method: "PATCH", body: JSON.stringify({ completed }) });
      await refresh();
    } catch (err) {
      checkbox.checked = !completed;
      showBanner(err.message);
    }
  }

  async function remove(t) {
    if (!window.confirm(`Delete "${t.title}"?`)) return;
    try {
      await api(`/tasks/${t.id}`, { method: "DELETE" });
      await refresh();
    } catch (err) {
      showBanner(err.message);
    }
  }

  async function addTask(event) {
    event.preventDefault();
    const msg = $("formMsg");
    const title = $("title").value.trim();
    if (!title) { setMsg(msg, "Please enter a title.", "err"); $("title").focus(); return; }
    const payload = {
      title,
      description: $("description").value.trim(),
      priority: $("priority").value,
      due_date: $("due_date").value || null,
    };
    try {
      await api("/tasks", { method: "POST", body: JSON.stringify(payload) });
      $("addForm").reset();
      $("priority").value = "medium";
      setMsg(msg, "Task added.", "ok");
      await refresh();
    } catch (err) {
      setMsg(msg, err.message, "err");
    }
  }

  // --- edit dialog -----------------------------------------------------------
  const dialog = $("editDialog");

  function openEdit(t) {
    $("e-id").value = t.id;
    $("e-title").value = t.title;
    $("e-description").value = t.description || "";
    $("e-priority").value = t.priority;
    $("e-due").value = t.due_date || "";
    setMsg($("e-msg"), "");
    dialog.showModal();
    $("e-title").focus();
  }

  async function saveEdit(event) {
    event.preventDefault();
    const title = $("e-title").value.trim();
    if (!title) { setMsg($("e-msg"), "Title must not be empty.", "err"); return; }
    const payload = {
      title,
      description: $("e-description").value.trim(),
      priority: $("e-priority").value,
      due_date: $("e-due").value || null,
    };
    try {
      await api(`/tasks/${$("e-id").value}`, { method: "PATCH", body: JSON.stringify(payload) });
      dialog.close();
      await refresh();
    } catch (err) {
      setMsg($("e-msg"), err.message, "err");
    }
  }

  // --- wiring ----------------------------------------------------------------
  $("apiUrl").textContent = API;
  $("docsLink").href = API + "/docs";
  $("addForm").addEventListener("submit", addTask);
  $("editForm").addEventListener("submit", saveEdit);
  $("e-cancel").addEventListener("click", () => dialog.close());

  document.querySelectorAll(".tab").forEach((btn) =>
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      statusFilter = btn.dataset.status;
      refresh();
    }));

  let timer;
  $("search").addEventListener("input", (e) => {
    clearTimeout(timer);
    timer = setTimeout(() => { query = e.target.value.trim(); refresh(); }, 250);
  });

  refresh();
  checkHealth();
  setInterval(checkHealth, 10000);
})();
