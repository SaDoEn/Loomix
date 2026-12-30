const MEDIA_BASE = 'http://localhost:9000/media/';
const VISIBILITY_LABELS = { public: '🌍 Усім', circle: '👥 Коло', private: '🔒 Лише я' };

function esc(s) {
    return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

async function apiFetch(url, options = {}) {
    const res = await fetch(url, {
        ...options,
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}`, ...(options.headers || {}) }
    });
    if (res.status === 401) {
        localStorage.removeItem('token');
        window.location.href = '/login';
    }
    return res;
}

function openUserProfile(userId) {
    window.location.href = `/public_profile?id=${userId}`;
}

async function showUsersList(kind, userId) {
    const res = await apiFetch(`/api/v1/subscriptions/${userId}/${kind}`);
    if (!res.ok) return;
    const users = await res.json();

    document.getElementById('users-modal-title').innerText = kind === 'followers' ? 'Підписники' : 'Підписки';
    const list = document.getElementById('users-list');
    list.innerHTML = users.length ? '' : '<li class="users-empty">Список порожній</li>';

    users.forEach(u => {
        const item = document.createElement('li');
        item.className = 'users-item';
        item.onclick = () => openUserProfile(u.id);
        item.innerHTML = `👤 <strong>${esc(u.username)}</strong> <span class="users-tag">@${esc(u.tag)}</span>`;
        list.append(item);
    });
    document.getElementById('users-modal').style.display = 'flex';
}

function closeUsersModal() {
    document.getElementById('users-modal').style.display = 'none';
}

function fillVisibilitySelect(select) {
    for (const [value, label] of Object.entries(VISIBILITY_LABELS)) {
        select.add(new Option(label, value));
    }
}
