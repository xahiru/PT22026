const list = document.getElementById('list');
const errorBox = document.getElementById('error');

async function api(path, method = 'GET', body) {
  const res = await fetch('/api' + path, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error(`Request failed (${res.status})`);
  return res.status === 204 ? null : res.json();
}

async function run(action) {
  try {
    errorBox.textContent = '';
    if (action) await action();
    render(await api('/tasks'));
  } catch (err) {
    errorBox.textContent = err.message;
  }
}

function render(tasks) {
  list.replaceChildren(...tasks.map((task) => {
    const li = document.createElement('li');
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.checked = task.done;
    box.onchange = () => run(() => api(`/tasks/${task.id}`, 'PUT', { done: box.checked }));
    const text = document.createElement('span');
    text.textContent = task.title;
    text.className = task.done ? 'done' : '';
    const del = document.createElement('button');
    del.textContent = 'Delete';
    del.onclick = () => run(() => api(`/tasks/${task.id}`, 'DELETE'));
    li.append(box, text, del);
    return li;
  }));
}

document.getElementById('form').addEventListener('submit', (e) => {
  e.preventDefault();
  const input = document.getElementById('title');
  run(async () => {
    await api('/tasks', 'POST', { title: input.value });
    input.value = '';
  });
});

run();
