let tasks = [];

const $ = id => document.getElementById(id);

function showMessage(message, isError = false) {
    $("message").textContent = message;
    $("message").className = isError ? "error" : "";
}

async function api(url, method = "GET", body = null) {
    const options = { method };

    if (body !== null) {
        options.headers = {
            "Content-Type": "application/json"
        };

        options.body = JSON.stringify(body);
    }

    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed.");
    }

    return data;
}

async function checkConnection() {
    try {
        await api("/api/health");

        $("connectionStatus").textContent =
            "● Backend & Database Connected";

        $("connectionStatus").className = "status online";

    } catch (error) {
        $("connectionStatus").textContent =
            "● Connection unavailable";

        $("connectionStatus").className = "status offline";
    }
}

async function loadTasks() {
    try {
        tasks = await api("/api/tasks");

        updateStats();
        renderTasks();

    } catch (error) {
        showMessage(error.message, true);
    }
}

function updateStats() {
    $("totalTasks").textContent = tasks.length;

    $("pendingTasks").textContent =
        tasks.filter(t => t.status === "Pending").length;

    $("progressTasks").textContent =
        tasks.filter(t => t.status === "In Progress").length;

    $("completedTasks").textContent =
        tasks.filter(t => t.status === "Completed").length;
}

function makeCell(text) {
    const td = document.createElement("td");
    td.textContent = text;
    return td;
}

function makeBadge(text) {
    const badge = document.createElement("span");

    badge.className =
        "badge " + text.toLowerCase().replaceAll(" ", "-");

    badge.textContent = text;

    return badge;
}

function makeButton(text, className, callback) {
    const button = document.createElement("button");

    button.type = "button";
    button.textContent = text;
    button.className = className;
    button.addEventListener("click", callback);

    return button;
}

function renderTasks() {
    const list = $("taskList");

    list.replaceChildren();

    const search = $("search").value.toLowerCase();
    const filter = $("filter").value;

    const filtered = tasks.filter(task => {
        const text = (
            task.title + " " + (task.description || "")
        ).toLowerCase();

        return text.includes(search) &&
            (filter === "All" || task.status === filter);
    });

    if (!filtered.length) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 5;
        cell.className = "empty";
        cell.textContent = "No tasks found.";

        row.appendChild(cell);
        list.appendChild(row);
        return;
    }

    filtered.forEach(task => {
        const row = document.createElement("tr");

        const titleCell = document.createElement("td");

        const title = document.createElement("strong");
        title.textContent = task.title;

        const description = document.createElement("div");
        description.className = "task-description";
        description.textContent = task.description || "";

        titleCell.append(title, description);

        const priorityCell = document.createElement("td");
        priorityCell.appendChild(makeBadge(task.priority));

        const statusCell = document.createElement("td");
        statusCell.appendChild(makeBadge(task.status));

        const dateCell = makeCell(task.due_date || "No deadline");

        const actionsCell = document.createElement("td");
        const actions = document.createElement("div");

        actions.className = "actions";

        actions.appendChild(
            makeButton("Edit", "edit", () => editTask(task))
        );

        if (task.status !== "Completed") {
            actions.appendChild(
                makeButton(
                    "Complete",
                    "complete",
                    () => completeTask(task)
                )
            );
        }

        actions.appendChild(
            makeButton(
                "Delete",
                "delete",
                () => deleteTask(task.id)
            )
        );

        actionsCell.appendChild(actions);

        row.append(
            titleCell,
            priorityCell,
            statusCell,
            dateCell,
            actionsCell
        );

        list.appendChild(row);
    });
}

$("taskForm").addEventListener("submit", async event => {
    event.preventDefault();

    const id = $("taskId").value;

    const task = {
        title: $("title").value.trim(),
        description: $("description").value.trim(),
        priority: $("priority").value,
        status: $("status").value,
        due_date: $("dueDate").value || null
    };

    $("saveBtn").disabled = true;

    try {
        const result = await api(
            id ? `/api/tasks/${id}` : "/api/tasks",
            id ? "PUT" : "POST",
            task
        );

        resetForm();
        showMessage(result.message);

        await loadTasks();

    } catch (error) {
        showMessage(error.message, true);

    } finally {
        $("saveBtn").disabled = false;
    }
});

function editTask(task) {
    $("taskId").value = task.id;
    $("title").value = task.title;
    $("description").value = task.description || "";
    $("priority").value = task.priority;
    $("status").value = task.status;
    $("dueDate").value = task.due_date || "";

    $("formTitle").textContent = "Edit Task";
    $("saveBtn").textContent = "Save Changes";

    $("taskForm").scrollIntoView({
        behavior: "smooth"
    });

    $("title").focus();
}

async function completeTask(task) {
    try {
        const updatedTask = {
            ...task,
            status: "Completed"
        };

        await api(
            `/api/tasks/${task.id}`,
            "PUT",
            updatedTask
        );

        showMessage("Task marked as completed.");
        await loadTasks();

    } catch (error) {
        showMessage(error.message, true);
    }
}

async function deleteTask(id) {
    if (!confirm("Are you sure you want to delete this task?")) {
        return;
    }

    try {
        await api(`/api/tasks/${id}`, "DELETE");

        if ($("taskId").value === String(id)) {
            resetForm();
        }

        showMessage("Task deleted successfully.");

        await loadTasks();

    } catch (error) {
        showMessage(error.message, true);
    }
}

function resetForm() {
    $("taskForm").reset();
    $("taskId").value = "";
    $("formTitle").textContent = "Create New Task";
    $("saveBtn").textContent = "+ Create Task";
}

$("cancelBtn").addEventListener("click", resetForm);
$("search").addEventListener("input", renderTasks);
$("filter").addEventListener("change", renderTasks);

checkConnection();
loadTasks();

setInterval(checkConnection, 15000);