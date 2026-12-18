// The frontend talks to the backend through Nginx: /api/* is proxied to the "backend" container.
const API = "/api";
const NEXT = { todo: "in_progress", in_progress: "done" };
const PREV = { in_progress: "todo", done: "in_progress" };

async function api(path, options = {}) {
  const res = await fetch(API + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
}

async function checkHealth() {
  const el = document.getElementById("status");
  try {
    const h = await api("/health");
    el.textContent = `Backend OK (container ${h.api_container}) · MySQL ${h.mysql_version} ${h.database} (container ${h.db_container}) · ${h.tasks} task(s) stored`;
    el.className = "status ok";
  } catch (e) {
    el.textContent = "Backend not reachable: " + e.message;
    el.className = "status err";
  }
}

function card(task) {
  const div = document.createElement("div");
  div.className = `card ${task.priority}`;
  div.innerHTML = `
    <strong></strong>
    <p class="desc"></p>
    <small>#${task.id} · ${task.priority} priority</small>
    <div class="buttons">
      ${PREV[task.status] ? '<button data-act="prev">&larr;</button>' : ""}
      ${NEXT[task.status] ? '<button data-act="next">&rarr;</button>' : ""}
      <button data-act="delete" class="del">Delete</button>
    </div>`;
  div.querySelector("strong").textContent = task.title;
  div.querySelector(".desc").textContent = task.description || "";
  div.querySelectorAll("button").forEach((b) =>
    b.addEventListener("click", async () => {
      const act = b.dataset.act;
      if (act === "delete") await api(`/tasks/${task.id}`, { method: "DELETE" });
      else
        await api(`/tasks/${task.id}`, {
          method: "PUT",
          body: JSON.stringify({ status: act === "next" ? NEXT[task.status] : PREV[task.status] }),
        });
      load();
    })
  );
  return div;
}

async function load() {
  const tasks = await api("/tasks");
  document.querySelectorAll(".column").forEach((col) => {
    const list = col.querySelector(".list");
    list.innerHTML = "";
    tasks.filter((t) => t.status === col.dataset.status).forEach((t) => list.appendChild(card(t)));
  });
  checkHealth();
}

document.getElementById("task-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await api("/tasks", {
    method: "POST",
    body: JSON.stringify({
      title: document.getElementById("title").value,
      description: document.getElementById("description").value,
      priority: document.getElementById("priority").value,
    }),
  });
  e.target.reset();
  load();
});

load().catch(checkHealth);
