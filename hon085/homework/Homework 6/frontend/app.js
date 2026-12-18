"use strict";

const $ = selector => document.querySelector(selector);
const titles = {todo: "To do", doing: "In progress", done: "Done"};
const tasksRoot = $("#tasks");
const form = $("#task-form");
const editor = $("#editor");
const query = $("#query");
const filter = $("#priority-filter");
let tasks = [];
let view = "board";
let editing = null;
let toastTimer;

function element(tag, className, text) {
  const node = document.createElement(tag);
  node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function icon(name) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  const use = document.createElementNS(ns, "use");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("class", "icon");
  use.setAttribute("href", "#" + name);
  svg.append(use);
  return svg;
}

async function api(path, method = "GET", body) {
  const response = await fetch("/api/tasks" + path, {
    method,
    headers: body ? {"Content-Type": "application/json"} : {},
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(10000)
  });
  if (response.status === 204) return;
  const result = await response.json().catch(() => null);
  if (!response.ok || !result) throw new Error(result?.error || "The server is unavailable.");
  return result;
}

function notify(message) {
  clearTimeout(toastTimer);
  $("#toast").textContent = message;
  $("#toast").hidden = false;
  toastTimer = setTimeout(() => $("#toast").hidden = true, 2800);
}

async function reload() {
  try {
    tasks = await api("");
    $("#failure").hidden = true;
    $("#create").disabled = false;
    render();
  } catch (error) {
    const retry = element("button", "", "Retry");
    retry.onclick = reload;
    $("#failure").replaceChildren("Could not load tasks. " + error.message, retry);
    $("#failure").hidden = false;
    $("#summary").textContent = "Connection unavailable";
  }
}

function showDate(task) {
  const node = element("span", "date");
  let label = "No due date";
  if (task.due_date) {
    const date = new Date(task.due_date + "T00:00:00");
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const tomorrow = new Date(today);
    tomorrow.setDate(today.getDate() + 1);
    label = date.toLocaleDateString("en-US", {
      month: "short", day: "numeric",
      year: date.getFullYear() === today.getFullYear() ? undefined : "numeric"
    });
    if (+date === +today) label = "Today";
    if (+date === +tomorrow) label = "Tomorrow";
    if (date < today && task.status !== "done") {
      node.classList.add("overdue");
      label += " · Overdue";
    }
    node.title = task.due_date;
  }
  node.append(icon("calendar"), label);
  return node;
}

function card(task) {
  const button = element("button", "card " + task.status);
  button.title = "Edit task";
  button.onclick = () => openEditor(task);
  const meta = element("span", "meta");
  const priority = task.priority[0].toUpperCase() + task.priority.slice(1);
  meta.append(element("span", "priority " + task.priority, priority), icon("edit"));
  button.append(meta, element("strong", "", task.title));
  if (view === "board") {
    if (task.details) button.append(element("span", "details", task.details));
    button.draggable = true;
    button.ondragstart = e => {
      e.dataTransfer.effectAllowed = "move";
      e.dataTransfer.setData("application/x-daymark-id", String(task.id));
    };
    button.ondragend = () => document.querySelectorAll(".dragover").forEach(lane => lane.classList.remove("dragover"));
  } else {
    const status = element("span", "list-status");
    status.append(icon(task.status), titles[task.status]);
    button.append(status);
  }
  button.append(showDate(task));
  return button;
}

function lane(status, items) {
  const column = element("section", "lane " + status);
  const heading = element("div", "heading");
  const add = element("button", "");
  add.append(icon("plus"));
  add.setAttribute("aria-label", "Add task to " + titles[status]);
  add.onclick = () => openEditor(null, status);
  heading.append(icon(status), element("h2", "", titles[status]), element("span", "count", items.length), add);
  const stack = element("div", "stack");
  if (!items.length) stack.append(element("p", "empty", "No tasks here"));
  stack.append(...items.map(card));
  column.append(heading, stack);
  column.ondragover = e => {
    if (e.dataTransfer.types.includes("application/x-daymark-id")) {
      e.preventDefault();
      column.classList.add("dragover");
    }
  };
  column.ondragleave = e => {
    if (!column.contains(e.relatedTarget)) column.classList.remove("dragover");
  };
  column.ondrop = async e => {
    e.preventDefault();
    column.classList.remove("dragover");
    const id = Number(e.dataTransfer.getData("application/x-daymark-id"));
    const task = tasks.find(item => item.id === id);
    if (!task || task.status === status) return;
    try {
      await api("/" + id, "PATCH", {status});
      notify("Moved to " + titles[status]);
      await reload();
    } catch (error) {
      notify(error.message);
    }
  };
  return column;
}

function render() {
  const completed = tasks.filter(task => task.status === "done").length;
  $("#meter").max = tasks.length || 1;
  $("#meter").value = completed;
  $("#summary").textContent = completed + " of " + tasks.length + " tasks complete";
  const search = query.value.trim().toLowerCase();
  const shown = tasks.filter(task =>
    (!filter.value || task.priority === filter.value) &&
    (task.title + " " + task.details).toLowerCase().includes(search)
  );
  tasksRoot.className = view;
  if (view === "board") {
    tasksRoot.replaceChildren(...Object.keys(titles).map(status =>
      lane(status, shown.filter(task => task.status === status))));
  } else {
    tasksRoot.replaceChildren(...shown.map(card));
    if (!shown.length) tasksRoot.append(element("p", "empty", "No tasks found"));
  }
}

function openEditor(task, status = "todo") {
  editing = task;
  form.reset();
  $("#form-error").hidden = true;
  $("#editor-title").textContent = task ? "Edit task" : "New task";
  $("#save").textContent = task ? "Save changes" : "Create task";
  $("#delete").hidden = !task;
  form.elements.status.value = status;
  if (task) {
    for (const field of ["title", "details", "priority", "status", "due_date"]) {
      form.elements[field].value = task[field] ?? "";
    }
  }
  editor.showModal();
}

async function saveTask(deleting) {
  const path = editing ? "/" + editing.id : "";
  const method = deleting ? "DELETE" : editing ? "PUT" : "POST";
  const fields = Object.fromEntries(new FormData(form));
  fields.due_date ||= null;
  for (const control of form.elements) control.disabled = true;
  editor.oncancel = e => e.preventDefault();
  try {
    await api(path, method, deleting ? undefined : fields);
    editor.close();
    if (!deleting) query.value = filter.value = "";
    notify(deleting ? "Task deleted" : editing ? "Changes saved" : "Task created");
    await reload();
  } catch (error) {
    $("#form-error").textContent = error.message;
    $("#form-error").hidden = false;
  } finally {
    for (const control of form.elements) control.disabled = false;
    editor.oncancel = null;
  }
}

document.querySelectorAll("[data-view]").forEach(button => {
  button.onclick = () => {
    view = button.dataset.view;
    document.querySelectorAll("[data-view]").forEach(other =>
      other.setAttribute("aria-pressed", String(button === other)));
    render();
  };
});
$("#today").textContent = new Date().toLocaleDateString("en-US", {weekday:"short", month:"short", day:"numeric"});
$("#create").onclick = () => openEditor(null);
query.oninput = filter.onchange = render;
$(".close").onclick = $("#cancel").onclick = () => editor.close();
$("#delete").onclick = () => {
  if (confirm("Delete “" + editing.title + "”? This cannot be undone.")) saveTask(true);
};
form.onsubmit = event => {
  event.preventDefault();
  saveTask(false);
};
reload();
