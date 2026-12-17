const API_URL = "/api/tasks";

const form = document.getElementById("task-form");
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const statusInput = document.getElementById("status");
const tasksBody = document.getElementById("tasks-body");
const message = document.getElementById("message");
const submitButton = document.getElementById("submit-button");
const cancelButton = document.getElementById("cancel-button");
const formHeading = document.getElementById("form-heading");

let editingId = null;

function showMessage(text, isError = false) {
    message.textContent = text;
    message.style.color = isError ? "#b93832" : "#17633a";
}

function makeCell(text) {
    const cell = document.createElement("td");
    cell.textContent = text || "";
    return cell;
}

function resetForm() {
    editingId = null;
    form.reset();
    submitButton.textContent = "Add Task";
    formHeading.textContent = "Add a Task";
    cancelButton.hidden = true;
}

async function loadTasks() {
    tasksBody.innerHTML = "";
    try {
        const response = await fetch(API_URL);
        if (!response.ok) throw new Error("Could not load tasks.");
        const tasks = await response.json();

        if (tasks.length === 0) {
            const row = document.createElement("tr");
            const cell = makeCell("No tasks yet. Add your first task above.");
            cell.colSpan = 5;
            row.appendChild(cell);
            tasksBody.appendChild(row);
            return;
        }

        tasks.forEach(task => {
            const row = document.createElement("tr");
            row.appendChild(makeCell(task.id));
            row.appendChild(makeCell(task.title));
            row.appendChild(makeCell(task.description));
            row.appendChild(makeCell(task.status));

            const actionsCell = document.createElement("td");
            const actions = document.createElement("div");
            actions.className = "actions";

            const editButton = document.createElement("button");
            editButton.textContent = "Edit";
            editButton.addEventListener("click", () => {
                editingId = task.id;
                titleInput.value = task.title;
                descriptionInput.value = task.description || "";
                statusInput.value = task.status;
                submitButton.textContent = "Update Task";
                formHeading.textContent = "Update Task";
                cancelButton.hidden = false;
                titleInput.focus();
                window.scrollTo({ top: 0, behavior: "smooth" });
            });

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";
            deleteButton.className = "danger";
            deleteButton.addEventListener("click", async () => {
                if (!confirm("Delete this task?")) return;
                try {
                    const result = await fetch(`${API_URL}/${task.id}`, { method: "DELETE" });
                    if (!result.ok) throw new Error("Delete failed.");
                    showMessage("Task deleted.");
                    await loadTasks();
                } catch (error) {
                    showMessage(error.message, true);
                }
            });

            actions.append(editButton, deleteButton);
            actionsCell.appendChild(actions);
            row.appendChild(actionsCell);
            tasksBody.appendChild(row);
        });
    } catch (error) {
        const row = document.createElement("tr");
        const cell = makeCell("Unable to load tasks. Check that all Docker services are running.");
        cell.colSpan = 5;
        row.appendChild(cell);
        tasksBody.appendChild(row);
        showMessage(error.message, true);
    }
}

form.addEventListener("submit", async event => {
    event.preventDefault();
    const payload = {
        title: titleInput.value.trim(),
        description: descriptionInput.value.trim(),
        status: statusInput.value
    };

    if (!payload.title) {
        showMessage("Please enter a task title.", true);
        return;
    }

    const url = editingId === null ? API_URL : `${API_URL}/${editingId}`;
    const method = editingId === null ? "POST" : "PUT";

    try {
        const response = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Could not save task.");

        showMessage(editingId === null ? "Task added successfully." : "Task updated successfully.");
        resetForm();
        await loadTasks();
    } catch (error) {
        showMessage(error.message, true);
    }
});

cancelButton.addEventListener("click", resetForm);
document.getElementById("refresh-button").addEventListener("click", loadTasks);

loadTasks();
