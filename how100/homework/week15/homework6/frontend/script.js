const API_URL = "/api/tasks";

const taskForm = document.getElementById("taskForm");
const taskIdInput = document.getElementById("taskId");
const taskTitleInput = document.getElementById("taskTitle");
const taskDescriptionInput = document.getElementById("taskDescription");

const taskList = document.getElementById("taskList");

const totalTasks = document.getElementById("totalTasks");
const pendingTasks = document.getElementById("pendingTasks");
const completedTasks = document.getElementById("completedTasks");

const taskCount = document.getElementById("taskCount");

const submitBtn = document.getElementById("submitBtn");
const formTitle = document.getElementById("formTitle");
const cancelEditBtn = document.getElementById("cancelEdit");

const formMessage = document.getElementById("formMessage");
const apiMessage = document.getElementById("apiMessage");

let tasks = [];
let activeFilter = "all";


// =====================================
// API REQUEST HELPER
// =====================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    let data = {};

    try {
        data = await response.json();
    } catch {
        data = {};
    }

    if (!response.ok) {
        throw new Error(data.error || "Server request failed.");
    }

    return data;
}


// =====================================
// MESSAGE HANDLER
// =====================================

function showMessage(element, message, type = "") {

    element.textContent = message;

    element.className = "message";

    if (type) {
        element.classList.add(type);
    }

}


// =====================================
// LOAD TASKS
// =====================================

async function loadTasks() {

    try {

        showMessage(apiMessage, "Loading tasks...");

        const response = await apiRequest(API_URL);

        tasks = Array.isArray(response)
            ? response
            : response.tasks || [];

        renderTasks();

        showMessage(apiMessage, "");

    } catch (error) {

        tasks = [];

        renderTasks();

        showMessage(
            apiMessage,
            "Cannot connect to the backend API. Please check the server.",
            "error"
        );

        console.error(error);

    }

}


// =====================================
// UPDATE STATISTICS
// =====================================

function updateStatistics() {

    const total = tasks.length;

    const completed = tasks.filter(
        task => task.status === "completed"
    ).length;

    const pending = total - completed;

    totalTasks.textContent = total;

    completedTasks.textContent = completed;

    pendingTasks.textContent = pending;

    taskCount.textContent = `${total} Tasks`;

}


// =====================================
// CREATE TASK CARD
// =====================================

function createTaskCard(task) {

    const card = document.createElement("article");

    card.className = "task-card";

    const top = document.createElement("div");
    top.className = "task-top";

    const title = document.createElement("h3");
    title.textContent = task.title;

    const badge = document.createElement("span");

    badge.className = `status-badge status-${task.status}`;

    badge.textContent = task.status.toUpperCase();

    top.append(title, badge);


    const description = document.createElement("p");

    description.textContent =
        task.description || "No description provided.";


    const actions = document.createElement("div");

    actions.className = "task-actions";


    const editButton = document.createElement("button");

    editButton.className = "action-btn edit-btn";

    editButton.textContent = "Edit";

    editButton.addEventListener("click", () => {
        editTask(task);
    });


    const completeButton = document.createElement("button");

    completeButton.className = "action-btn complete-btn";

    completeButton.textContent =
        task.status === "completed"
            ? "Mark Pending"
            : "Complete";

    completeButton.addEventListener("click", () => {
        toggleTaskStatus(task);
    });


    const deleteButton = document.createElement("button");

    deleteButton.className = "action-btn delete-btn";

    deleteButton.textContent = "Delete";

    deleteButton.addEventListener("click", () => {
        deleteTask(task.id);
    });


    actions.append(
        editButton,
        completeButton,
        deleteButton
    );

    card.append(
        top,
        description,
        actions
    );

    return card;

}


// =====================================
// DISPLAY TASKS
// =====================================

function renderTasks() {

    updateStatistics();

    taskList.replaceChildren();

    const filteredTasks = tasks.filter(task => {

        if (activeFilter === "all") {
            return true;
        }

        return task.status === activeFilter;

    });


    if (filteredTasks.length === 0) {

        const empty = document.createElement("div");

        empty.className = "empty-state";

        empty.textContent = "No tasks found.";

        taskList.appendChild(empty);

        return;

    }


    filteredTasks.forEach(task => {

        taskList.appendChild(
            createTaskCard(task)
        );

    });

}


// =====================================
// ADD OR UPDATE TASK
// =====================================

taskForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const id = taskIdInput.value;

    const title = taskTitleInput.value.trim();

    const description = taskDescriptionInput.value.trim();

    if (!title) {

        showMessage(
            formMessage,
            "Please enter a task title.",
            "error"
        );

        return;

    }


    const existingTask = tasks.find(
        task => String(task.id) === String(id)
    );

    const payload = {
        title,
        description,
        status: existingTask?.status || "pending"
    };


    try {

        submitBtn.disabled = true;

        showMessage(formMessage, "Saving task...");


        if (id) {

            await apiRequest(`${API_URL}/${id}`, {
                method: "PUT",
                body: JSON.stringify(payload)
            });

            showMessage(
                formMessage,
                "Task updated successfully!",
                "success"
            );

        } else {

            await apiRequest(API_URL, {
                method: "POST",
                body: JSON.stringify(payload)
            });

            showMessage(
                formMessage,
                "Task added successfully!",
                "success"
            );

        }


        taskForm.reset();

        resetEditMode();

        await loadTasks();

    } catch (error) {

        showMessage(
            formMessage,
            error.message,
            "error"
        );

    } finally {

        submitBtn.disabled = false;

    }

});


// =====================================
// EDIT TASK
// =====================================

function editTask(task) {

    taskIdInput.value = task.id;

    taskTitleInput.value = task.title;

    taskDescriptionInput.value = task.description || "";

    formTitle.textContent = "Update Task";

    submitBtn.textContent = "Update Task";

    cancelEditBtn.hidden = false;

    showMessage(
        formMessage,
        "Editing selected task."
    );

    taskTitleInput.focus();

}


// =====================================
// RESET EDIT MODE
// =====================================

function resetEditMode() {

    taskIdInput.value = "";

    formTitle.textContent = "Create New Task";

    submitBtn.textContent = "+ Add Task";

    cancelEditBtn.hidden = true;

}


// =====================================
// CANCEL EDIT
// =====================================

cancelEditBtn.addEventListener("click", function() {

    taskForm.reset();

    resetEditMode();

    showMessage(formMessage, "");

});


// =====================================
// COMPLETE OR REOPEN TASK
// =====================================

async function toggleTaskStatus(task) {

    const newStatus =
        task.status === "completed"
            ? "pending"
            : "completed";

    try {

        await apiRequest(`${API_URL}/${task.id}`, {

            method: "PUT",

            body: JSON.stringify({
                title: task.title,
                description: task.description || "",
                status: newStatus
            })

        });

        await loadTasks();

    } catch (error) {

        showMessage(
            apiMessage,
            error.message,
            "error"
        );

    }

}


// =====================================
// DELETE TASK
// =====================================

async function deleteTask(id) {

    const confirmed = confirm(
        "Are you sure you want to delete this task?"
    );

    if (!confirmed) {
        return;
    }

    try {

        await apiRequest(`${API_URL}/${id}`, {
            method: "DELETE"
        });

        await loadTasks();

        showMessage(
            apiMessage,
            "Task deleted successfully!",
            "success"
        );

    } catch (error) {

        showMessage(
            apiMessage,
            error.message,
            "error"
        );

    }

}


// =====================================
// TASK FILTERS
// =====================================

document.querySelectorAll(".filter-btn").forEach(button => {

    button.addEventListener("click", function() {

        document.querySelectorAll(".filter-btn").forEach(btn => {
            btn.classList.remove("active");
        });

        this.classList.add("active");

        activeFilter = this.dataset.filter;

        renderTasks();

    });

});


// =====================================
// INITIALIZE APPLICATION
// =====================================

document.addEventListener("DOMContentLoaded", loadTasks);