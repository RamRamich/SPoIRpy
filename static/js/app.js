// app/static/js/app.js

// Экранирование: названия и описания вводит пользователь — в innerHTML их нельзя вставлять как есть
function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, c => (
        { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
    ));
}

async function loadProjects() {
    const list = document.getElementById('projects-list');
    if (!list) return;

    try {
        const res = await fetch('/api/projects/', { credentials: 'include' });
        if (res.status === 401) {
            list.innerHTML = `<p class="msg-err">✖ ${esc(T.not_authorized)}</p>`;
            return;
        }
        const projects = await res.json();
        if (projects.length === 0) {
            list.innerHTML = `<p>${esc(T.no_projects)}</p>`;
            return;
        }
        list.innerHTML = projects.map(p => `
            <div class="card">
                <h3>${esc(p.name)}</h3>
                <p>${esc(p.description || T.no_description)}</p>
                <a href="/tasks-page?project_id=${encodeURIComponent(p.id)}" class="btn">${esc(T.open_tasks)}</a>
            </div>`).join('');
    } catch (e) {
        list.innerHTML = `<p class="msg-err">✖ ${esc(T.load_error)}</p>`;
    }
}

async function createProject(e) {
    e.preventDefault();
    const res = await fetch('/api/projects/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
            name: document.getElementById('project-name').value,
            description: document.getElementById('project-desc').value,
            owner_id: 0 // сервер подставит ID из сессии
        })
    });
    if (res.ok) {
        document.getElementById('create-project-form').reset();
        loadProjects();
    } else {
        alert(T.create_error);
    }
}

async function createProject(e) {
    e.preventDefault();
    const res = await fetch('/app/projects/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
            name: document.getElementById('project-name').value,
            description: document.getElementById('project-desc').value,
            owner_id: 0 // сервер подставит ID из сессии
        })
    });
    if (res.ok) {
        document.getElementById('create-project-form').reset();
        loadProjects();
    } else {
        alert(T.create_error);
    }
}



document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('projects-list')) {
        loadProjects();
        const form = document.getElementById('create-project-form');
        if (form) form.addEventListener('submit', createProject);
    }
});