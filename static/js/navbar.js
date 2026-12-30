let searchTimeout = null;

function handleSearch() {
    clearTimeout(searchTimeout);
    const query = document.getElementById('searchInput').value.trim();
    const results = document.getElementById('searchResults');

    if (!query.replace(/^@+/, '')) {
        results.style.display = 'none';
        return;
    }
    searchTimeout = setTimeout(() => runSearch(query, results), 300);
}

async function runSearch(query, results) {
    const res = await apiFetch(`/api/v1/users/search?q=${encodeURIComponent(query)}`);
    if (!res.ok) return;

    const users = await res.json();
    results.innerHTML = '';

    if (users.length === 0) {
        results.innerHTML = '<div class="navbar-empty">Нікого не знайдено</div>';
    } else {
        users.slice(0, 5).forEach(u => results.append(buildResultRow(u)));
        if (users.length > 5) results.append(buildMoreRow(users.length, query));
    }
    results.style.display = 'block';
}

function buildResultRow(user) {
    const row = document.createElement('div');
    row.className = 'navbar-result';
    row.onclick = () => openUserProfile(user.id);
    row.innerHTML = `<span>👤 <strong>${esc(user.username)}</strong> <span class="navbar-tag">@${esc(user.tag)}</span></span><span>Перейти ➔</span>`;
    return row;
}

function buildMoreRow(total, query) {
    const row = document.createElement('div');
    row.className = 'navbar-more';
    row.textContent = `Більше користувачів (${total}) 🔍`;
    row.onclick = () => goToFullSearch(query);
    return row;
}

function handleSearchKeyDown(event) {
    if (event.key !== 'Enter') return;
    const query = event.target.value.trim();
    if (query.replace(/^@+/, '')) goToFullSearch(query);
}

function goToFullSearch(query) {
    window.location.href = `/search?q=${encodeURIComponent(query)}`;
}

document.addEventListener('click', (e) => {
    const box = document.querySelector('.navbar-search');
    if (box && !box.contains(e.target)) document.getElementById('searchResults').style.display = 'none';
});

document.getElementById('logout-link').addEventListener('click', (e) => {
    e.preventDefault();
    localStorage.removeItem('token');
    window.location.href = '/login';
});

document.querySelector(`.navbar-link[href="${location.pathname}"]`)?.classList.add('active');
