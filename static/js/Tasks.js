// static/js/tasks.js — страница задач проекта (использует T и esc() из app.js)
const projectId = document.getElementById('tasks-page').dataset.projectId;

async function filesHtml(taskId) {
    const res = await fetch(`/api/files/task/${taskId}`, { credentials: 'include' });
    if (!res.ok) return '';
    const files = await res.json();
    if (!files.length) return '';
    const items = files.map(f => {
        const kb = f.file_size ? ` (${Math.max(1, Math.round(f.file_size / 1024))} KB)` : '';
        return `<li>${esc(f.file_name)}${kb} —
            <a href="/api/files/download/${f.id}" target="_blank" rel="noopener">${esc(T.open)}</a>,
            <a href="/api/files/download/${f.id}?download=true">${esc(T.download)}</a></li>`;
    }).join('');
    return `<strong>${esc(T.files)}:</strong><ul class="files">${items}</ul>`;
}

async function loadTasks() {
    const list = document.getElementById('tasks-list');
    const select = document.getElementById('file-task-select');
    const res = await fetch(`/api/tasks/?project_id=${projectId}`, { credentials: 'include' });

    if (res.status === 401 || res.status === 403) {
        list.innerHTML = `<p class="msg-err">✖ ${esc(T.not_authorized)}</p>`;
        return;
    }
    const tasks = await res.json();

    select.innerHTML = `<option value="">${esc(T.choose_task)}</option>` +
        tasks.map(t => `<option value="${esc(t.id)}">${esc(t.title)}</option>`).join('');

    if (!tasks.length) {
        list.innerHTML = `<p>${esc(T.no_tasks)}</p>`;
        return;
    }
    const cards = await Promise.all(tasks.map(async t => `
        <div class="card">
            <h4>${esc(t.title)}</h4>
            <p>${esc(t.description || '')}</p>
            <small>${esc(T.status)}: ${esc(t.status)}</small>
            ${await filesHtml(t.id)}
        </div>`));
    list.innerHTML = cards.join('');
}

async function createTask(e) {
    e.preventDefault();
    const res = await fetch('/api/tasks/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
            title: document.getElementById('task-title').value,
            description: document.getElementById('task-desc').value,
            project_id: parseInt(projectId),
            creator_id: 0 // сервер подставит ID из сессии
        })
    });
    if (res.ok) { e.target.reset(); loadTasks(); } else { alert(T.create_error); }
}

async function uploadFile(file) {
    const status = document.getElementById('upload-status');
    const taskId = document.getElementById('file-task-select').value;
    if (!taskId) { alert(T.pick_task_first); return; }
    if (!file.name.toLowerCase().endsWith('.pdf')) { alert(T.pdf_only); return; }

    status.className = '';
    status.textContent = `${T.uploading} ${file.name}…`;

    const formData = new FormData();
    formData.append('uploaded_file', file);
    formData.append('task_id', taskId);

    const res = await fetch('/api/files/upload-file', { method: 'POST', body: formData, credentials: 'include' });
    if (res.ok) {
        status.className = 'msg-ok';
        status.textContent = `✔ ${T.uploaded}`;
        loadTasks();
    } else {
        const err = await res.json().catch(() => ({}));
        status.className = 'msg-err';
        status.textContent = `✖ ${typeof err.detail === 'string' ? err.detail : T.upload_error}`;
    }
}

function setupDropZone() {
    const zone = document.getElementById('drop-zone');
    const input = document.getElementById('file-input');

    zone.addEventListener('click', () => input.click());
    zone.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); }
    });
    zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('dragover'); });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
    zone.addEventListener('drop', e => {
        e.preventDefault();
        zone.classList.remove('dragover');
        if (e.dataTransfer.files[0]) uploadFile(e.dataTransfer.files[0]);
    });
    input.addEventListener('change', e => {
        if (e.target.files[0]) uploadFile(e.target.files[0]);
        e.target.value = '';
    });
}

document.addEventListener('DOMContentLoaded', () => {
    loadTasks();
    document.getElementById('create-task-form').addEventListener('submit', createTask);
    setupDropZone();
});