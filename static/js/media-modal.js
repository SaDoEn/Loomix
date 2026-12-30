let userPosts = [];
let currentIndex = 0;

fillVisibilitySelect(document.getElementById('modalVisibility'));

function renderLikeState(post) {
    document.getElementById('likesCount').innerText = post.likes_count || 0;
    document.getElementById('likeBtn').classList.toggle('liked', !!post.is_liked);
}

function renderVisibility(post) {
    const select = document.getElementById('modalVisibility');
    select.hidden = !canEditVisibility();
    select.value = post.visibility;
}

async function changeVisibility(visibility) {
    const post = userPosts[currentIndex];
    const res = await apiFetch(`/api/v1/media/${post.id}/visibility`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ visibility })
    });
    if (!res.ok) {
        renderVisibility(post);
        return;
    }
    post.visibility = (await res.json()).visibility;
    const badge = document.getElementById(`badge-${post.id}`);
    if (badge) badge.textContent = VISIBILITY_LABELS[post.visibility];
}

function openMediaModalById(postId) {
    openMediaModal(userPosts.findIndex(p => p.id === postId));
}

function openMediaModal(index) {
    const post = userPosts[index];
    if (!post) return;
    currentIndex = index;

    const author = getModalAuthor();
    document.getElementById('modalAuthorName').innerText = author.name;
    document.getElementById('modalAuthorAvatar').src = author.avatar;
    document.getElementById('modalCaption').innerText = (post.title || '') + (post.description ? ` — ${post.description}` : '');
    document.getElementById('commentInput').value = '';

    renderMediaContent(post);
    renderVisibility(post);
    loadComments(post.id);
    document.getElementById('mediaModal').style.display = 'flex';
}

function renderMediaContent(post) {
    const container = document.getElementById('modalMediaContent');
    const fullUrl = MEDIA_BASE + post.file_url;

    if (post.file_type === 'video') {
        container.innerHTML = `<video src="${fullUrl}" controls autoplay></video>`;
        const video = container.querySelector('video');
        video.volume = parseFloat(localStorage.getItem('videoVolume') ?? 1);
        video.muted = localStorage.getItem('videoMuted') === 'true';
        video.addEventListener('volumechange', () => {
            localStorage.setItem('videoVolume', video.volume);
            localStorage.setItem('videoMuted', video.muted);
        });
    } else {
        container.innerHTML = `<img src="${fullUrl}" onclick="openLightbox('${fullUrl}')">`;
    }

    renderLikeState(post);
}

function navigateMedia(dir) {
    if (!userPosts.length) return;
    const next = (currentIndex + dir + userPosts.length) % userPosts.length;
    openMediaModal(next);
}

function closeMediaModal() {
    document.getElementById('mediaModal').style.display = 'none';
    document.getElementById('modalMediaContent').innerHTML = '';
}

async function toggleLike() {
    const post = userPosts[currentIndex];
    const res = await apiFetch(`/api/v1/media/${post.id}/like`, { method: 'POST' });
    if (res.ok) {
        const data = await res.json();
        post.is_liked = data.is_liked;
        post.likes_count = data.likes_count;
        renderLikeState(post);
    }
}

async function loadComments(mediaId) {
    const res = await apiFetch(`/api/v1/media/${mediaId}/comments`);
    if (!res.ok) return;

    const comments = await res.json();
    const list = document.getElementById('commentsList');
    list.innerHTML = '';

    comments.forEach(c => {
        const row = document.createElement('div');
        row.className = 'comment-item';

        const user = document.createElement('span');
        user.className = 'comment-user';
        user.textContent = c.username + ':';

        const text = document.createElement('span');
        text.textContent = c.text;
        row.append(user, text);

        if (c.can_delete) {
            const del = document.createElement('button');
            del.className = 'comment-delete';
            del.textContent = 'видалити';
            del.onclick = () => deleteComment(c.id);
            row.append(del);
        }
        list.append(row);
    });
}

async function submitComment() {
    const input = document.getElementById('commentInput');
    const text = input.value.trim();
    if (!text) return;

    const post = userPosts[currentIndex];
    const res = await apiFetch(`/api/v1/media/${post.id}/comments`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
    });
    if (res.ok) {
        input.value = '';
        loadComments(post.id);
    }
}

async function deleteComment(commentId) {
    const post = userPosts[currentIndex];
    const res = await apiFetch(`/api/v1/media/${post.id}/comments/${commentId}`, { method: 'DELETE' });
    if (res.ok) loadComments(post.id);
}

function openLightbox(url) {
    document.getElementById('lightboxImg').src = url;
    document.getElementById('lightbox').style.display = 'flex';
}

function closeLightbox() {
    document.getElementById('lightbox').style.display = 'none';
}
