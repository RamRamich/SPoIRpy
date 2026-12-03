// app/static/js/app.js

function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, c => (
        { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
    ));
}

async function api(url, options = {}) {
    const res = await fetch(url, { credentials: 'include', ...options });
    if (res.status === 401) {
        window.location.href = '/';
        throw new Error('Unauthorized');
    }
    return res;
}

// ================= ПРОЕКТЫ =================

async function loadProjects() {
    const list = document.getElementById('projects-list');
    if (!list) return;
    try {
        const res = await api('/api/projects/');
        const projects = await res.json();
        if (projects.length === 0) {
            list.innerHTML = `<p>${esc(T.no_projects)}</p>`;
            return;
        }
        list.innerHTML = projects.map(p => `
            <div class="card" data-id="${p.id}">
                <h3>${esc(p.name)}</h3>
                <p>${esc(p.description || T.no_description)}</p>
                <div class="actions">
                    <a href="/tasks-page?project_id=${p.id}" class="btn">${esc(T.open_tasks)}</a>
                    <button class="btn btn-danger" onclick="deleteProject(${p.id})">
                        Удалить
                    </button>
                    <button class="btn btn-secondary" onclick="showMembers(${p.id})">
                        Участники
                    </button>
                </div>
                <div class="members-panel" id="members-${p.id}" style="display:none;"></div>
            </div>`).join('');
    } catch (e) {
        list.innerHTML = `<p class="msg-err">✖ ${esc(T.load_error)}</p>`;
    }
}

async function createProject(e) {
    e.preventDefault();
    const res = await api('/api/projects/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            name: document.getElementById('project-name').value,
            description: document.getElementById('project-desc').value,
            owner_id: 0,
        })
    });
    if (res.ok) {
        e.target.reset();
        loadProjects();
    } else {
        const err = await res.json().catch(() => ({}));
        alert(err.detail || T.create_error);
    }
}

async function deleteProject(id) {
    if (!confirm('Удалить проект вместе со всеми задачами?')) return;
    const res = await api(`/api/projects/${id}`, { method: 'DELETE' });
    if (res.ok || res.status === 204) {
        loadProjects();
    } else {
        const err = await res.json().catch(() => ({}));
        alert(err.detail || 'Не удалось удалить');
    }
}

async function showMembers(projectId) {
    const panel = document.getElementById(`members-${projectId}`);
    if (panel.style.display === 'block') {
        panel.style.display = 'none';
        return;
    }
    panel.style.display = 'block';
    panel.innerHTML = '<p>Загрузка...</p>';

    try {
        const [membersRes, usersRes] = await Promise.all([
            api(`/api/projects/${projectId}/members`),
            api(`/api/users/`).catch(() => null),
        ]);
        const members = await membersRes.json();
        const allUsers = usersRes && usersRes.ok ? await usersRes.json() : [];

        const memberIds = new Set(members.map(m => m.user_id));
        const candidates = allUsers.filter(u => !memberIds.has(u.id));

        panel.innerHTML = `
            <h4>Участники</h4>
            <ul>
                ${members.map(m => `
                    <li>User #${m.user_id} — <em>${esc(m.role)}</em></li>
                `).join('') || '<li>Пока никого</li>'}
            </ul>
            <h4>Добавить участника</h4>
            <form onsubmit="addMember(event, ${projectId})">
                <select id="new-member-${projectId}" required>
                    <option value="">Выберите пользователя...</option>
                    ${candidates.map(u => `
                        <option value="${u.id}">${esc(u.username)} (${esc(u.full_name)})</option>
                    `).join('')}
                </select>
                <select id="new-role-${projectId}">
                    <option value="programmer">Программист</option>
                    <option value="artist">Художник</option>
                    <option value="designer">Дизайнер</option>
                    <option value="sound">Звукорежиссёр</option>
                    <option value="qa">Тестировщик</option>
                    <option value="lead">Тимлид</option>
                </select>
                <button class="btn">Добавить</button>
            </form>`;
    } catch (e) {
        panel.innerHTML = '<p class="msg-err">Не удалось загрузить участников</p>';
    }
}

async function addMember(e, projectId) {
    e.preventDefault();
    const targetId = document.getElementById(`new-member-${projectId}`).value;
    const role = document.getElementById(`new-role-${projectId}`).value;
    if (!targetId) return;

    const res = await api(
        `/api/projects/${projectId}/members?target_user_id=${targetId}&role=${role}`,
        { method: 'POST' }
    );
    if (res.ok) {
        showMembers(projectId);
        showMembers(projectId);
    } else {
        const err = await res.json().catch(() => ({}));
        alert(err.detail || 'Не удалось добавить');
    }
}

// ================= ИНИЦИАЛИЗАЦИЯ =================

document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('projects-list')) {
        loadProjects();
        const form = document.getElementById('create-project-form');
        if (form) form.addEventListener('submit', createProject);
    }
});