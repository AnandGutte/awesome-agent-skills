const theme = document.querySelector('#theme');
const preference = window.matchMedia('(prefers-color-scheme: dark)');

function applyTheme(value) {
  document.documentElement.dataset.theme = value;
  theme.setAttribute('aria-pressed', String(value === 'dark' || (value === 'system' && preference.matches)));
}

function savedTheme() {
  try {
    const value = localStorage.getItem('awesome-skills-theme');
    if (value === 'dark' || value === 'light') return value;
  } catch {
    // The site also works with storage disabled.
  }
  return 'system';
}

applyTheme(savedTheme());
theme.hidden = false;
theme.addEventListener('click', () => {
  const next = theme.getAttribute('aria-pressed') === 'true' ? 'light' : 'dark';
  applyTheme(next);
  try {
    localStorage.setItem('awesome-skills-theme', next);
  } catch {
    // The theme still applies to this page.
  }
});
preference.addEventListener('change', () => applyTheme(document.documentElement.dataset.theme));

const status = document.querySelector('#copy-status');
let statusTimeout;
document.querySelectorAll('button[data-command]').forEach(button => {
  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(button.dataset.command);
      status.textContent = 'Install command copied.';
    } catch {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(button.previousElementSibling);
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = 'Command selected. Use your device’s copy shortcut.';
    }
    window.clearTimeout(statusTimeout);
    statusTimeout = window.setTimeout(() => { status.textContent = ''; }, 4000);
  });
});

const filters = document.querySelector('#filters');
if (filters) {
  const search = document.querySelector('#search');
  const category = document.querySelector('#category');
  const agent = document.querySelector('#agent');
  const view = document.querySelector('#view');
  const fields = { q: search, category, agent, view };
  const grid = document.querySelector('#cards');
  const cards = [...grid.querySelectorAll('[data-skill]')];
  const resultCount = document.querySelector('#result-count');
  const liveCount = document.querySelector('#filter-status');
  const empty = document.querySelector('#empty');
  const rank = {
    popular: [...cards].sort((a, b) => Number(b.dataset.installs) - Number(a.dataset.installs)),
    recent: [...cards].sort((a, b) => b.dataset.added.localeCompare(a.dataset.added)),
  };
  let previousView;
  let countTimeout;

  function render() {
    const terms = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const ordered = rank[view.value] || cards;
    if (view.value !== previousView) {
      grid.append(...ordered);
      previousView = view.value;
    }
    let visible = 0;
    ordered.forEach(card => {
      const data = card.dataset;
      const viewMatch = view.value === 'popular' ? Number(data.installs) > 0 :
        (view.value !== 'official' && view.value !== 'community') || view.value === data.origin;
      card.hidden = !viewMatch || (category.value && category.value !== data.category) ||
        (agent.value && !data.agents.split(' ').includes(agent.value)) ||
        !terms.every(term => data.search.toLowerCase().includes(term));
      if (!card.hidden) visible += 1;
    });
    resultCount.textContent = `${visible} ${visible === 1 ? 'skill' : 'skills'}`;
    window.clearTimeout(countTimeout);
    countTimeout = window.setTimeout(() => {
      liveCount.textContent = resultCount.textContent;
    }, 250);
    empty.hidden = visible > 0;
  }

  function readUrl() {
    const url = new URL(location.href);
    Object.entries(fields).forEach(([key, field]) => {
      field.value = (url.searchParams.get(key) || '').slice(0, 150);
      if (field.selectedIndex === -1) field.value = '';
    });
    render();
  }

  function update() {
    const url = new URL(location.href);
    Object.entries(fields).forEach(([key, field]) => {
      if (field.value) url.searchParams.set(key, field.value);
      else url.searchParams.delete(key);
    });
    history.replaceState(null, '', url);
    render();
  }

  search.maxLength = 150;
  search.addEventListener('input', update);
  [category, agent, view].forEach(field => field.addEventListener('change', update));
  document.querySelector('#reset').addEventListener('click', () => {
    Object.values(fields).forEach(field => { field.value = ''; });
    update();
    search.focus();
  });
  window.addEventListener('popstate', readUrl);
  filters.hidden = false;
  document.querySelector('#filter-help').hidden = false;
  readUrl();
}
