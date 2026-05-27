(function () {
  'use strict';

  // ── Browser shim (Chrome uses chrome.*, Firefox exposes browser.*) ──
  const api = (typeof browser !== 'undefined' ? browser : chrome).storage.local;

  // ── Helpers ───────────────────────────────────────────────

  function uid() {
    if (typeof crypto !== 'undefined' && crypto.randomUUID) return crypto.randomUUID();
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
      var r = (Math.random() * 16) | 0;
      return (c === 'x' ? r : (r & 0x3) | 0x8).toString(16);
    });
  }

  function debounce(fn, ms) {
    var t;
    return function () { clearTimeout(t); t = setTimeout(fn, ms); };
  }

  // ── State ─────────────────────────────────────────────────

  var state = { notes: [], activeId: null, theme: 'dark' };

  async function loadState() {
    var data = await api.get(['nt_notes', 'nt_active', 'nt_theme']);
    state.notes    = data.nt_notes  || [];
    state.activeId = data.nt_active || null;
    state.theme    = data.nt_theme  || 'dark';
  }

  function saveState() {
    api.set({ nt_notes: state.notes, nt_active: state.activeId, nt_theme: state.theme });
  }

  // ── DOM refs ──────────────────────────────────────────────

  var editor   = document.getElementById('editor');
  var tabBar   = document.getElementById('tab-bar');
  var newBtn   = document.getElementById('new-btn');
  var themeBtn = document.getElementById('theme-btn');

  // ── Render ────────────────────────────────────────────────

  function tabLabel(note) {
    var line = note.content.split('\n')[0].trim();
    return line ? line.slice(0, 14) : 'Untitled';
  }

  function render() {
    tabBar.querySelectorAll('.tab').forEach(function (t) { t.remove(); });

    state.notes.forEach(function (note) {
      var tab = document.createElement('div');
      tab.className = 'tab' + (note.id === state.activeId ? ' active' : '');
      tab.dataset.id = note.id;

      var label = document.createElement('span');
      label.className = 'tab-label';
      label.textContent = tabLabel(note);

      var close = document.createElement('button');
      close.className = 'tab-close';
      close.dataset.id = note.id;
      close.setAttribute('aria-label', 'Delete note');
      close.textContent = '×'; /* × */

      tab.appendChild(label);
      tab.appendChild(close);
      tabBar.insertBefore(tab, newBtn);
    });

    var activeTab = tabBar.querySelector('.tab.active');
    if (activeTab) activeTab.scrollIntoView({ inline: 'nearest', block: 'nearest' });

    syncThemeIcon();
  }

  function syncThemeIcon() {
    themeBtn.textContent = state.theme === 'dark' ? '☀' : '☾'; /* ☀ / ☾ */
  }

  // ── Note helpers ──────────────────────────────────────────

  function getActive() {
    return state.notes.find(function (n) { return n.id === state.activeId; }) || null;
  }

  function rawText() {
    var t = editor.innerText;
    return t === '\n' ? '' : t;
  }

  function flushEditor() {
    var note = getActive();
    if (note) note.content = rawText();
  }

  function loadEditor(note) {
    editor.innerText = note ? note.content : '';
    updatePlaceholder();
    editor.focus();
  }

  // ── Note operations ───────────────────────────────────────

  function activateNote(id) {
    flushEditor();
    state.activeId = id;
    loadEditor(getActive());
    saveState();
    render();
  }

  function newNote() {
    flushEditor();
    var note = { id: uid(), content: '', updatedAt: Date.now() };
    state.notes.push(note);
    state.activeId = note.id;
    loadEditor(note);
    saveState();
    render();
  }

  function deleteNote(id) {
    var idx = state.notes.findIndex(function (n) { return n.id === id; });
    if (idx === -1) return;
    state.notes.splice(idx, 1);
    if (state.notes.length === 0) {
      state.notes.push({ id: uid(), content: '', updatedAt: Date.now() });
    }
    if (state.activeId === id) {
      state.activeId = state.notes[Math.min(idx, state.notes.length - 1)].id;
    }
    loadEditor(getActive());
    saveState();
    render();
  }

  // ── Auto-save (debounced) ─────────────────────────────────

  var doSave = debounce(function () {
    var note = getActive();
    if (!note) return;
    note.content   = rawText();
    note.updatedAt = Date.now();
    saveState();
    render(); /* updates tab label */
  }, 400);

  // ── Placeholder ───────────────────────────────────────────

  function updatePlaceholder() {
    if (rawText().trim() === '') {
      editor.setAttribute('data-empty', '');
    } else {
      editor.removeAttribute('data-empty');
    }
  }

  // ── Theme ─────────────────────────────────────────────────

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    state.theme = theme;
    syncThemeIcon();
  }

  function toggleTheme() {
    applyTheme(state.theme === 'dark' ? 'light' : 'dark');
    saveState();
  }

  // ── Events ────────────────────────────────────────────────

  // Tab bar — event delegation for tab clicks and close buttons
  tabBar.addEventListener('click', function (e) {
    var closeBtn = e.target.closest('.tab-close');
    var tab      = e.target.closest('.tab');
    if (closeBtn) {
      deleteNote(closeBtn.dataset.id);
    } else if (tab) {
      activateNote(tab.dataset.id);
    }
  });

  newBtn.addEventListener('click', newNote);
  themeBtn.addEventListener('click', toggleTheme);

  editor.addEventListener('input', function () {
    updatePlaceholder();
    doSave();
  });

  // Strip HTML on paste
  editor.addEventListener('paste', function (e) {
    e.preventDefault();
    var text = (e.clipboardData || window.clipboardData).getData('text/plain');
    try {
      document.execCommand('insertText', false, text);
    } catch (ex) {
      var sel = window.getSelection();
      if (sel && sel.rangeCount) {
        sel.deleteFromDocument();
        sel.getRangeAt(0).insertNode(document.createTextNode(text));
      }
    }
  });

  // Tab key inserts spaces
  editor.addEventListener('keydown', function (e) {
    if (e.key === 'Tab') {
      e.preventDefault();
      document.execCommand('insertText', false, '    ');
    }
  });

  // ── Init ──────────────────────────────────────────────────

  (async function init() {
    await loadState();
    applyTheme(state.theme);

    if (state.notes.length === 0) {
      state.notes.push({ id: uid(), content: '', updatedAt: Date.now() });
    }
    if (!state.notes.find(function (n) { return n.id === state.activeId; })) {
      state.activeId = state.notes[0].id;
    }

    loadEditor(getActive());
    render();
  })();

})();
