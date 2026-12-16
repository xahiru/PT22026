
const API = "/api/tasks";

const form = document.getElementById("task-form");
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const taskList = document.getElementById("task-list");
const submitButton = document.getElementById("submit-button");
const cancelButton = document.getElementById("cancel-button");

let editingId = null;

async function loadTasks() {
    try {
        const response = await fetch(API);
        if (!response.ok) throw new Error("Could not load tasks");

        const tasks = await response.json();
        taskList.innerHTML = "";

        if (tasks.length === 0) {
            taskList.innerHTML = '<p class="empty">No tasks yet. Add your first task!</p>';
            return;
        }

        tasks.forEach(task => {
            const card = document.createElement("div");
            card.className = "task";

            const heading = document.createElement("h3");
            heading.textContent = task.title;

            const description = document.createElement("p");
            description.textContent = task.description || "No description";

            const status = document.createElement("small");
            status.textContent = "Status: " + task.status;

            const actions = document.createElement("div");
            actions.className = "task-actions";

            const editButton = document.createElement("button");
            editButton.className = "edit";
            editButton.textContent = "Edit";
            editButton.addEventListener("click", () => editTask(task));

            const deleteButton = document.createElement("button");
            deleteButton.className = "delete";
            deleteButton.textContent = "Delete";
            deleteButton.addEventListener("click", () => deleteTask(task.id));

            actions.append(editButton, deleteButton);
            card.append(heading, description, status, actions);
            taskList.appendChild(card);
        });
    } catch (error) {
        taskList.textContent = "Error loading tasks: " + error.message;
    }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const data = {
        title: titleInput.value.trim(),
        description: descriptionInput.value.trim(),
        status: "Pending"
    };

    try {
        const url = editingId ? `${API}/${editingId}` : API;
        const method = editingId ? "PUT" : "POST";

        const response = await fetch(url, {
            method,
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || "Request failed");
        }

        resetForm();
        loadTasks();
    } catch (error) {
        alert(error.message);
    }
});

function editTask(task) {
    editingId = task.id;
    titleInput.value = task.title;
    descriptionInput.value = task.description || "";
    submitButton.textContent = "Update Task";
    document.getElementById("form-title").textContent = "Edit Task";
    cancelButton.hidden = false;
    titleInput.focus();
}

function resetForm() {
    editingId = null;
    form.reset();
    submitButton.textContent = "Add Task";
    document.getElementById("form-title").textContent = "Add New Task";
    cancelButton.hidden = true;
}

cancelButton.addEventListener("click", resetForm);

async function deleteTask(id) {
    if (!confirm("Are you sure you want to delete this task?")) return;

    try {
        const response = await fetch(`${API}/${id}`, {
            method: "DELETE"
        });

        if (!response.ok) throw new Error("Could not delete task");
        loadTasks();
    } catch (error) {
        alert(error.message);
    }
}

loadTasks();
