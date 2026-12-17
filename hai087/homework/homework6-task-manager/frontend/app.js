const STATUS_LABELS = { todo: "To do", in_progress: "In progress", done: "Done" };

const form = document.getElementById("taskForm");
const taskIdInput = document.getElementById("taskId");
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const statusInput = document.getElementById("status");
const saveBtn = document.getElementById("saveBtn");
const cancelBtn = document.getElementById("cancelBtn");
const message = document.getElementById("message");
const taskBody = document.getElementById("taskBody");

function showMessage(text) {
  message.textContent = text || "";
}

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || "Request failed (" + response.status + ")");
  }
  return data;
}

async function checkHealth() {
  const backend = document.getElementById("backendStatus");
  const db = document.getElementById("dbStatus");
  try {
    const data = await request("/api/health");
    document.getElementById("appName").textContent = data.app;
    document.title = data.app;
    backend.textContent = "running";
    backend.className = "ok";
    db.textContent = data.database;
    db.className = data.database === "connected" ? "ok" : "bad";
  } catch (err) {
    backend.textContent = "unreachable";
    backend.className = "bad";
    db.textContent = "unknown";
    db.className = "bad";
  }
}

function cell(text) {
  const td = document.createElement("td");
  td.textContent = text;
  return td;
}

function renderTasks(tasks) {
  taskBody.innerHTML = "";
  if (tasks.length === 0) {
    const tr = document.createElement("tr");
    const td = cell("No tasks yet.");
    td.colSpan = 5;
    tr.appendChild(td);
    taskBody.appendChild(tr);
    return;
  }
  tasks.forEach((task) => {
    const tr = document.createElement("tr");
    tr.appendChild(cell(task.id));
    tr.appendChild(cell(task.title));
    tr.appendChild(cell(task.description || ""));

    const statusTd = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = "badge " + task.status;
    badge.textContent = STATUS_LABELS[task.status] || task.status;
    statusTd.appendChild(badge);
    tr.appendChild(statusTd);

    const actionsTd = document.createElement("td");
    actionsTd.className = "actions";
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.className = "small";
    editBtn.onclick = () => startEdit(task);
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.className = "small danger";
    delBtn.onclick = () => deleteTask(task.id);
    actionsTd.appendChild(editBtn);
    actionsTd.appendChild(delBtn);
    tr.appendChild(actionsTd);

    taskBody.appendChild(tr);
  });
}

async function loadTasks() {
  try {
    renderTasks(await request("/api/tasks"));
  } catch (err) {
    showMessage(err.message);
  }
}

function resetForm() {
  form.reset();
  taskIdInput.value = "";
  saveBtn.textContent = "Add Task";
  cancelBtn.hidden = true;
  showMessage("");
}

function startEdit(task) {
  taskIdInput.value = task.id;
  titleInput.value = task.title;
  descriptionInput.value = task.description || "";
  statusInput.value = task.status;
  saveBtn.textContent = "Update Task";
  cancelBtn.hidden = false;
  titleInput.focus();
}

async function deleteTask(id) {
  if (!confirm("Delete this task?")) return;
  try {
    await request("/api/tasks/" + id, { method: "DELETE" });
    loadTasks();
  } catch (err) {
    showMessage(err.message);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = JSON.stringify({
    title: titleInput.value,
    description: descriptionInput.value,
    status: statusInput.value,
  });
  const id = taskIdInput.value;
  try {
    await request(id ? "/api/tasks/" + id : "/api/tasks", {
      method: id ? "PUT" : "POST",
      headers: { "Content-Type": "application/json" },
      body: body,
    });
    resetForm();
    loadTasks();
  } catch (err) {
    showMessage(err.message);
  }
});

cancelBtn.addEventListener("click", resetForm);

checkHealth();
loadTasks();
setInterval(checkHealth, 10000);
