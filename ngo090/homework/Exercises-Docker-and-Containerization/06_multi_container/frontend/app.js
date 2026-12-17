const API_URL = "http://localhost:5001/api";

const taskForm = document.getElementById("task-form");
const tasksList = document.getElementById("tasks-list");
const taskCount = document.getElementById("task-count");
const formMessage = document.getElementById("form-message");
const refreshButton = document.getElementById("refresh-button");
const taskModal = document.getElementById("task-modal");
const openAddTaskButton = document.getElementById("open-add-task");
const closeAddTaskButton = document.getElementById("close-add-task");
const homeTasksButton = document.getElementById("home-tasks-button");
const tabButtons = document.querySelectorAll(".tab-button");
const tabPanels = document.querySelectorAll(".tab-panel");
const homeTaskCount = document.getElementById("home-task-count");
const homeCompletedCount = document.getElementById("home-completed-count");
const homeRemainingCount = document.getElementById("home-remaining-count");

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

async function loadTasks() {
    try {
        const response = await fetch(`${API_URL}/tasks`);

        if (!response.ok) {
            throw new Error("Could not load tasks.");
        }

        const tasks = await response.json();
        renderTasks(tasks);
    } catch (error) {
        taskCount.textContent = "The backend is not available.";
        tasksList.innerHTML = `<p class="empty">${escapeHtml(error.message)}</p>`;
    }
}

function renderTasks(tasks) {
    taskCount.textContent = `${tasks.length} task${tasks.length === 1 ? "" : "s"}`;
    const completed = tasks.filter((task) => task.status === "completed").length;
    homeTaskCount.textContent = tasks.length;
    homeCompletedCount.textContent = completed;
    homeRemainingCount.textContent = tasks.length - completed;

    if (tasks.length === 0) {
        tasksList.innerHTML = '<p class="empty">No tasks yet. Add your first task.</p>';
        return;
    }

    tasksList.innerHTML = tasks.map((task) => `
        <article class="task ${task.status === "completed" ? "completed" : ""}">
            <div>
                <h3>${escapeHtml(task.title)}</h3>
                <p>${escapeHtml(task.description || "No description")}</p>
            </div>
            <div class="task-actions">
                ${task.status === "completed"
                    ? '<span class="complete">Completed</span>'
                    : `<button class="complete" data-action="complete" data-id="${task.id}">Complete</button>`}
                <button class="remove" data-action="delete" data-id="${task.id}">Delete</button>
            </div>
        </article>
    `).join("");
}

taskForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const formData = new FormData(taskForm);
    const task = {
        title: formData.get("title"),
        description: formData.get("description"),
    };

    try {
        const response = await fetch(`${API_URL}/tasks`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(task),
        });

        if (!response.ok) {
            throw new Error("Could not add task.");
        }

        taskForm.reset();
        formMessage.textContent = "Task added successfully.";
        closeModal();
        await loadTasks();
    } catch (error) {
        formMessage.textContent = error.message;
    }
});

tasksList.addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");

    if (!button) {
        return;
    }

    const taskId = button.dataset.id;
    const action = button.dataset.action;

    try {
        if (action === "complete") {
            const tasksResponse = await fetch(`${API_URL}/tasks`);
            const tasks = await tasksResponse.json();
            const task = tasks.find((item) => String(item.id) === taskId);

            await fetch(`${API_URL}/tasks/${taskId}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    title: task.title,
                    description: task.description,
                    status: "completed",
                }),
            });
        }

        if (action === "delete") {
            await fetch(`${API_URL}/tasks/${taskId}`, { method: "DELETE" });
        }

        await loadTasks();
    } catch (error) {
        taskCount.textContent = error.message;
    }
});

refreshButton.addEventListener("click", loadTasks);

function showTab(tabName) {
    tabButtons.forEach((button) => {
        button.classList.toggle("active", button.dataset.tab === tabName);
    });

    tabPanels.forEach((panel) => {
        panel.classList.toggle("active", panel.id === `${tabName}-tab`);
    });
}

tabButtons.forEach((button) => {
    button.addEventListener("click", () => showTab(button.dataset.tab));
});

homeTasksButton.addEventListener("click", () => showTab("tasks"));

function closeModal() {
    taskModal.classList.remove("open");
    taskModal.setAttribute("aria-hidden", "true");
}

openAddTaskButton.addEventListener("click", () => {
    taskModal.classList.add("open");
    taskModal.setAttribute("aria-hidden", "false");
    document.getElementById("title").focus();
});

closeAddTaskButton.addEventListener("click", closeModal);

taskModal.addEventListener("click", (event) => {
    if (event.target === taskModal) {
        closeModal();
    }
});

loadTasks();
