const API = '/api/tasks';

const STATUS_LABELS = {
  todo: 'To do',
  in_progress: 'In progress',
  done: 'Done'
};

const PRIORITY_LABELS = {
  low: 'Low',
  medium: 'Medium',
  high: 'High'
};

let tasks = [];
let activeFilter = 'all';
let editingId = null;
let messageTimer = null;

const elements = {
  stats: {
    total: document.getElementById('stat-total'),
    todo: document.getElementById('stat-todo'),
    progress: document.getElementById('stat-progress'),
    done: document.getElementById('stat-done')
  },
  taskList: document.getElementById('task-list'),
  emptyState: document.getElementById('empty-state'),
  taskSummary: document.getElementById('task-summary'),
  filters: document.querySelectorAll('.filter'),
  form: document.getElementById('task-form'),
  formTitle: document.getElementById('form-title'),
  formSubtitle: document.getElementById('form-subtitle'),
  formMode: document.getElementById('form-mode'),
  formSubmit: document.getElementById('form-submit'),
  formCancel: document.getElementById('form-cancel'),
  formMessage: document.getElementById('form-message'),
  taskId: document.getElementById('task-id'),
  title: document.getElementById('task-title'),
  description: document.getElementById('task-description'),
  priority: document.getElementById('task-priority'),
  status: document.getElementById('task-status'),
  due: document.getElementById('task-due')
};

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (character) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  })[character]);
}

function formatDate(value) {
  if (!value) return 'No due date';

  const text = String(value);
  const date = new Date(text.length === 10 ? `${text}T00:00:00` : text);

  if (Number.isNaN(date.getTime())) return text;

  return new Intl.DateTimeFormat('en', {
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  }).format(date);
}

function showMessage(text, type = '') {
  window.clearTimeout(messageTimer);
  elements.formMessage.textContent = text;
  elements.formMessage.className = `form-message ${type}`.trim();

  if (text) {
    messageTimer = window.setTimeout(() => {
      elements.formMessage.textContent = '';
      elements.formMessage.className = 'form-message';
    }, 4000);
  }
}

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options
  });

  if (!response.ok) {
    let payload = null;
    try {
      payload = await response.json();
    } catch (error) {
      payload = null;
    }
    throw new Error(payload?.error || `Request failed with status ${response.status}`);
  }

  if (response.status === 204) return null;
  return response.json();
}

function updateStats() {
  elements.stats.total.textContent = tasks.length;
  elements.stats.todo.textContent = tasks.filter((task) => task.status === 'todo').length;
  elements.stats.progress.textContent = tasks.filter((task) => task.status === 'in_progress').length;
  elements.stats.done.textContent = tasks.filter((task) => task.status === 'done').length;
}

function renderTask(task) {
  const due = task.due_date ? formatDate(task.due_date) : 'No due date';
  const description = task.description
    ? `<p class="task-desc">${escapeHtml(task.description)}</p>`
    : '';

  const options = Object.entries(STATUS_LABELS)
    .map(([value, label]) => `<option value="${value}"${value === task.status ? ' selected' : ''}>${label}</option>`)
    .join('');

  const updated = task.updated_at
    ? `<span>Updated ${escapeHtml(formatDate(task.updated_at))}</span>`
    : '';

  return `
    <article class="task-card status-${task.status}" data-id="${task.id}">
      <div class="task-main">
        <div class="task-top">
          <span class="priority priority-${task.priority}">${PRIORITY_LABELS[task.priority]}</span>
          <span class="status-pill status-${task.status}">${STATUS_LABELS[task.status]}</span>
        </div>
        <h3 class="task-title">${escapeHtml(task.title)}</h3>
        ${description}
        <div class="task-meta">
          <span>Due ${escapeHtml(due)}</span>
          ${updated}
        </div>
      </div>
      <div class="task-actions">
        <label for="status-${task.id}">Status</label>
        <select class="status-select" id="status-${task.id}" data-action="status" data-id="${task.id}">
          ${options}
        </select>
        <div class="task-buttons">
          <button class="btn-icon edit" type="button" data-action="edit" data-id="${task.id}">Edit</button>
          <button class="btn-icon delete" type="button" data-action="delete" data-id="${task.id}">Delete</button>
        </div>
      </div>
    </article>
  `;
}

function render() {
  updateStats();

  const visible = activeFilter === 'all'
    ? tasks
    : tasks.filter((task) => task.status === activeFilter);

  elements.taskSummary.textContent = tasks.length === 0
    ? 'No tasks yet'
    : `Showing ${visible.length} of ${tasks.length} tasks`;

  elements.taskList.innerHTML = visible.map(renderTask).join('');

  if (visible.length === 0) {
    elements.emptyState.hidden = false;
    elements.taskList.hidden = true;
  } else {
    elements.emptyState.hidden = true;
    elements.taskList.hidden = false;
  }
}

async function loadTasks() {
  try {
    tasks = await apiRequest(API);
    render();
  } catch (error) {
    tasks = [];
    render();
    showMessage(error.message, 'error');
  }
}

function resetForm() {
  editingId = null;
  elements.form.reset();
  elements.taskId.value = '';
  elements.formTitle.textContent = 'Add a task';
  elements.formSubtitle.textContent = 'Capture something you need to finish.';
  elements.formMode.textContent = 'New';
  elements.formSubmit.textContent = 'Add task';
  elements.formCancel.hidden = true;
}

function startEdit(id) {
  const task = tasks.find((item) => item.id === id);
  if (!task) return;

  editingId = id;
  elements.taskId.value = String(id);
  elements.title.value = task.title;
  elements.description.value = task.description || '';
  elements.priority.value = task.priority;
  elements.status.value = task.status;
  elements.due.value = task.due_date || '';

  elements.formTitle.textContent = 'Edit task';
  elements.formSubtitle.textContent = 'Update the details and save your changes.';
  elements.formMode.textContent = 'Editing';
  elements.formSubmit.textContent = 'Save changes';
  elements.formCancel.hidden = false;

  showMessage('', '');
  elements.form.scrollIntoView({ behavior: 'smooth', block: 'start' });
  elements.title.focus();
}

async function deleteTask(id) {
  const task = tasks.find((item) => item.id === id);
  if (!task) return;

  if (!window.confirm(`Delete "${task.title}"?`)) return;

  try {
    await apiRequest(`${API}/${id}`, { method: 'DELETE' });
    if (editingId === id) resetForm();
    await loadTasks();
    showMessage('Task deleted.', 'success');
  } catch (error) {
    showMessage(error.message, 'error');
  }
}

async function updateStatus(id, status) {
  try {
    await apiRequest(`${API}/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ status })
    });
    await loadTasks();
    showMessage('Task status updated.', 'success');
  } catch (error) {
    showMessage(error.message, 'error');
    await loadTasks();
  }
}

elements.taskList.addEventListener('click', (event) => {
  const button = event.target.closest('button[data-action]');
  if (!button) return;

  const id = Number(button.dataset.id);
  if (button.dataset.action === 'edit') startEdit(id);
  if (button.dataset.action === 'delete') deleteTask(id);
});

elements.taskList.addEventListener('change', (event) => {
  const select = event.target.closest('select[data-action="status"]');
  if (!select) return;

  updateStatus(Number(select.dataset.id), select.value);
});

elements.filters.forEach((button) => {
  button.addEventListener('click', () => {
    activeFilter = button.dataset.filter;
    elements.filters.forEach((item) => {
      const active = item === button;
      item.classList.toggle('active', active);
      item.setAttribute('aria-selected', String(active));
    });
    render();
  });
});

elements.form.addEventListener('submit', async (event) => {
  event.preventDefault();

  const title = elements.title.value.trim();
  if (!title) {
    showMessage('Title is required.', 'error');
    elements.title.focus();
    return;
  }

  const wasEditing = editingId !== null;
  const payload = {
    title,
    description: elements.description.value.trim(),
    priority: elements.priority.value,
    status: elements.status.value,
    due_date: elements.due.value || null
  };

  elements.formSubmit.disabled = true;
  elements.formSubmit.textContent = 'Saving...';

  try {
    await apiRequest(wasEditing ? `${API}/${editingId}` : API, {
      method: wasEditing ? 'PUT' : 'POST',
      body: JSON.stringify(payload)
    });

    resetForm();
    await loadTasks();
    showMessage(wasEditing ? 'Task updated.' : 'Task added.', 'success');
  } catch (error) {
    showMessage(error.message, 'error');
    elements.formSubmit.textContent = wasEditing ? 'Save changes' : 'Add task';
  } finally {
    elements.formSubmit.disabled = false;
  }
});

elements.formCancel.addEventListener('click', () => {
  resetForm();
  showMessage('', '');
});

loadTasks();
