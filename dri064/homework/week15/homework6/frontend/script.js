const form = document.getElementById("task-form");
const saveButton = document.getElementById("save");
const cancelButton = document.getElementById("cancel");
const message = document.getElementById("message");
const statusNames = { todo: "To do", doing: "Doing", done: "Done" };
let editing = null; // the task being edited, or null when adding

// Call the backend. Nginx passes /api to the backend container.
async function api(method, path, body) {
  const response = await fetch("/api" + path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "The server did not answer.");
  return data;
}

// Run an action, then reload the list. Show a message if something fails.
async function run(action) {
  message.textContent = "";
  try {
    await action();
    showTasks(await api("GET", "/tasks"));
  } catch (error) {
    message.textContent = error.message;
  }
}

function makeButton(text, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.addEventListener("click", onClick);
  return button;
}

function makeCard(task) {
  const card = document.createElement("article");
  const title = document.createElement("h3");
  title.textContent = task.title;

  const details = document.createElement("p");
  details.textContent = `Priority: ${task.priority}` + (task.due_date ? `, due ${task.due_date}` : "");

  const status = document.createElement("select");
  status.setAttribute("aria-label", "Status of " + task.title);
  for (const [value, name] of Object.entries(statusNames)) {
    status.add(new Option(name, value, false, value === task.status));
  }
  status.addEventListener("change", () =>
    run(() => api("PUT", "/tasks/" + task.id, { ...task, status: status.value })));

  const actions = document.createElement("div");
  actions.className = "actions";
  actions.append(
    status,
    makeButton("Edit", () => startEdit(task)),
    makeButton("Delete", () => {
      if (!confirm("Delete this task?")) return;
      if (editing?.id === task.id) stopEdit();
      run(() => api("DELETE", "/tasks/" + task.id));
    }),
  );
  card.append(title, details, actions);
  return card;
}

function showTasks(tasks) {
  for (const column of document.querySelectorAll("[data-status]")) {
    const own = tasks.filter((task) => task.status === column.dataset.status);
    column.replaceChildren(...own.map(makeCard));
    if (!own.length) column.textContent = "No tasks";
  }
}

function startEdit(task) {
  editing = task;
  form.elements.title.value = task.title;
  form.elements.priority.value = task.priority;
  form.elements.due_date.value = task.due_date || "";
  saveButton.textContent = "Save changes";
  cancelButton.hidden = false;
  form.elements.title.focus();
}

function stopEdit() {
  editing = null;
  form.reset();
  saveButton.textContent = "Add task";
  cancelButton.hidden = true;
}

cancelButton.addEventListener("click", stopEdit);
form.addEventListener("submit", (event) => {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(form));
  run(async () => {
    if (editing) await api("PUT", "/tasks/" + editing.id, { ...editing, ...values });
    else await api("POST", "/tasks", values);
    stopEdit();
  });
});

run(async () => {});
