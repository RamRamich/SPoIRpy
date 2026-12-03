// app/static/js/tasks.js
const projectId = document.getElementById('tasks-page').dataset.projectId;

async function api(url, options = {}) {
    const res = await fetch(url, { credentials: 'include', ...options });
    if (res.status === 401) {
        window.location.href = '/';
        throw new Error('Unauthorized');
    }
    return res;
}

// ---------- Загрузка ----------

async function loadTasks() {
    const list = document.getElementById('tasks-list');
    const res = await api(`/api/tasks/?project_id=${projectId}`);
    if (!res.ok) {
        list.innerHTML = `<p class="msg-err">✖ ${esc(T.not_authorized)}</p>`;
        return;
    }
    const tasks = await res.json();
    if (!tasks.length) {
        list.innerHTML = `<p>${esc(T.no_tasks)}</p>`;
        return;
    }
    const html = await Promise.all(tasks.map(renderTask));
    list.innerHTML = html.join('');
    bindUploadZones();
}

async function renderTask(t) {
    const filesRes = await api(`/api/files/task/${t.id}`);
    const files = filesRes.ok ? await filesRes.json() : [];

    const filesBlock = files.length ? `
        <ul class="files">
            ${files.map(f => `
                <li>
                    <a href="/api/files/download/${f.id}" target="_blank">${esc(f.file_name)}</a>
                    <button class="btn btn-sm btn-danger"
                            onclick="deleteFile(${f.id})">✖</button>
                </li>`).join('')}
        </ul>` : '';

    return `
        <div class="card task-card" data-task-id="${t.id}">
            <div class="card-header">
                <h4>${esc(t.title)}</h4>
                <button class="btn btn-danger btn-sm"
                        onclick="deleteTask(${t.id})">Удалить</button>
            </div>
            <p>${esc(t.description || '')}</p>
            <small>${esc(T.status)}: ${esc(t.status)}</small>

            ${filesBlock}

            <div class="drop-zone" data-task-id="${t.id}" tabindex="0" role="button">
                ${esc(T.drop_hint)}
                <input type="file" accept=".pdf,application/pdf" hidden>
            </div>
            <p class="upload-status" role="status"></p>
        </div>`;
}

// ---------- Действия ----------

async function deleteTask(id) {
    if (!confirm('Удалить задачу?')) return;
    const res = await api(`/api/tasks/${id}`, { method: 'DELETE' });
    if (res.ok || res.status === 204) loadTasks();
    else alert('Не удалось удалить задачу');
}

async function deleteFile(id) {
    if (!confirm('Удалить файл?')) return;
    const res = await api(`/api/files/${id}`, { method: 'DELETE' });
    if (res.ok || res.status === 204) loadTasks();
    else alert('Не удалось удалить файл');
}

async function createTask(e) {
    e.preventDefault();
    const res = await api('/api/tasks/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            title: document.getElementById('task-title').value,
            description: document.getElementById('task-desc').value,
            project_id: parseInt(projectId),
            creator_id: 0,
            priority: 'medium',
            status: 'backlog',
        })
    });
    if (res.ok) {
        e.target.reset();
        loadTasks();
    } else {
        const err = await res.json().catch(() => ({}));
        alert(typeof err.detail === 'string' ? err.detail : 'Ошибка');
    }
}

async function uploadFileForTask(taskId, file, statusEl) {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
        statusEl.className = 'upload-status msg-err';
        statusEl.textContent = `✖ ${T.pdf_only}`;
        return;
    }
    statusEl.className = 'upload-status';
    statusEl.textContent = `${T.uploading} ${file.name}…`;

    const fd = new FormData();
    fd.append('uploaded_file', file);
    fd.append('task_id', taskId);

    const res = await api('/api/files/upload-file', { method: 'POST', body: fd });
    if (res.ok) {
        statusEl.className = 'upload-status msg-ok';
        statusEl.textContent = `✔ ${T.uploaded}`;
        // Перерисовать список, чтобы обновить файлы в карточке
        setTimeout(loadTasks, 600);
    } else {
        const err = await res.json().catch(() => ({}));
        statusEl.className = 'upload-status msg-err';
        statusEl.textContent = `✖ ${typeof err.detail === 'string' ? err.detail : T.upload_error}`;
    }
}

// ---------- Привязка Drop & Drop ----------

function bindUploadZones() {
    document.querySelectorAll('.drop-zone').forEach(zone => {
        const taskId = parseInt(zone.dataset.taskId);
        const input = zone.querySelector('input[type=file]');
        const statusEl = zone.parentElement.querySelector('.upload-status');

        zone.addEventListener('click', () => input.click());
        zone.addEventListener('keydown', e => {
            if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); }
        });
        zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('dragover'); });
        zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
        zone.addEventListener('drop', e => {
            e.preventDefault();
            zone.classList.remove('dragover');
            if (e.dataTransfer.files[0]) uploadFileForTask(taskId, e.dataTransfer.files[0], statusEl);
        });
        input.addEventListener('change', e => {
            if (e.target.files[0]) uploadFileForTask(taskId, e.target.files[0], statusEl);
            e.target.value = '';
        });
    });
}

// ---------- Инициализация ----------

document.addEventListener('DOMContentLoaded', () => {
    loadTasks();
    document.getElementById('create-task-form').addEventListener('submit', createTask);
});