// ---------------------------------------------------------------------------
// Toast helper
// ---------------------------------------------------------------------------
function showToast(msg, duration = 2200) {
  const toast = document.getElementById('toast');
  if (!toast) return;
  toast.textContent = msg;
  toast.classList.add('show');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toast.classList.remove('show'), duration);
}

// ---------------------------------------------------------------------------
// Like / comment buttons (home + explore feeds)
// ---------------------------------------------------------------------------
function initFeedInteractions() {
  document.querySelectorAll('[data-like-btn]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const postId = btn.dataset.postId;
      try {
        const res = await fetch(`/api/posts/${postId}/like`, { method: 'POST' });
        const data = await res.json();
        if (data.ok) {
          const countEl = btn.querySelector('[data-like-count]');
          if (countEl) countEl.textContent = data.likes;
          btn.classList.toggle('liked', data.liked);
        }
      } catch (err) {
        showToast("Couldn't reach the server");
      }
    });
  });

  document.querySelectorAll('[data-comment-btn]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const postId = btn.dataset.postId;
      try {
        const res = await fetch(`/api/posts/${postId}/comment`, { method: 'POST' });
        const data = await res.json();
        if (data.ok) {
          const countEl = btn.querySelector('[data-comment-count]');
          if (countEl) countEl.textContent = data.comments;
          showToast('Comment added');
        }
      } catch (err) {
        showToast("Couldn't reach the server");
      }
    });
  });

  document.querySelectorAll('[data-share-btn]').forEach((btn) => {
    btn.addEventListener('click', () => showToast('Link copied to clipboard'));
  });
}

// ---------------------------------------------------------------------------
// Live search on Explore page (debounced)
// ---------------------------------------------------------------------------
function initLiveSearch() {
  const input = document.querySelector('.search-box input[name="q"]');
  if (!input) return;
  const form = input.closest('form');
  let timer;
  input.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(() => form.submit(), 450);
  });
}

// ---------------------------------------------------------------------------
// Post composer page
// ---------------------------------------------------------------------------
function initComposer() {
  const textarea = document.getElementById('post-text');
  if (!textarea) return; // not on this page

  const charCount = document.getElementById('char-count');
  const categoryRow = document.getElementById('category-row');
  const postBtn = document.getElementById('post-now-btn');
  const photoInput = document.getElementById('photo-input');
  const thumbRow = document.getElementById('photo-thumb-row');
  const draftsLink = document.getElementById('drafts-link');
  const mapBox = document.getElementById('map-box');
  const changeLocation = document.getElementById('change-location');

  let selectedCategory = categoryRow.querySelector('.category-pill.selected')?.dataset.category || 'other';

  textarea.addEventListener('input', () => {
    const len = textarea.value.length;
    charCount.textContent = `${len} / 500`;
    charCount.classList.toggle('warn', len > 400 && len <= 500);
    charCount.classList.toggle('over', len > 500);
  });

  categoryRow.querySelectorAll('.category-pill').forEach((pill) => {
    pill.addEventListener('click', () => {
      categoryRow.querySelectorAll('.category-pill').forEach((p) => p.classList.remove('selected'));
      pill.classList.add('selected');
      selectedCategory = pill.dataset.category;
    });
  });

  photoInput?.addEventListener('change', () => {
    thumbRow.innerHTML = '';
    Array.from(photoInput.files).slice(0, 6).forEach((file) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const img = document.createElement('img');
        img.className = 'photo-thumb';
        img.src = e.target.result;
        thumbRow.appendChild(img);
      };
      reader.readAsDataURL(file);
    });
    if (photoInput.files.length) showToast(`${photoInput.files.length} photo(s) attached`);
  });

  mapBox?.addEventListener('click', () => showToast('Map view opened'));
  changeLocation?.addEventListener('click', () => showToast('Location picker opened'));

  draftsLink?.addEventListener('click', async () => {
    const text = textarea.value.trim();
    if (!text) {
      showToast('Nothing to save yet');
      return;
    }
    try {
      const res = await fetch('/api/drafts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, category: selectedCategory }),
      });
      const data = await res.json();
      if (data.ok) {
        showToast('Saved to drafts');
        draftsLink.textContent = `Drafts (${data.draft_count})`;
      }
    } catch (err) {
      showToast("Couldn't save draft");
    }
  });

  postBtn.addEventListener('click', async () => {
    const text = textarea.value.trim();
    if (!text) {
      showToast("Say what's happening before you post");
      textarea.focus();
      return;
    }
    if (text.length > 500) {
      showToast('Post is too long — trim it to 500 characters');
      return;
    }

    postBtn.disabled = true;
    postBtn.textContent = 'Posting…';

    try {
      const res = await fetch('/api/posts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, category: selectedCategory }),
      });
      const data = await res.json();
      if (data.ok) {
        showToast('Posted to your neighborhood feed');
        setTimeout(() => { window.location.href = '/home'; }, 700);
      } else {
        showToast(data.error || 'Something went wrong');
        resetPostButton();
      }
    } catch (err) {
      showToast("Couldn't reach the server");
      resetPostButton();
    }
  });

  function resetPostButton() {
    postBtn.disabled = false;
    postBtn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M4 12l16-8-6 16-2.5-6.5L4 12z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg> Post Now`;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  initFeedInteractions();
  initLiveSearch();
  initComposer();
});
