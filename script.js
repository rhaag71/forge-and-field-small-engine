(() => {
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('#site-nav');

  toggle.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') === 'true';
    toggle.setAttribute('aria-expanded', String(!open));
    nav.classList.toggle('open', !open);
  });

  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) {
      nav.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && nav.classList.contains('open')) {
      nav.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.focus();
    }
  });

  const form = document.querySelector('#service-form');
  const result = document.querySelector('#form-result');
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const data = new FormData(form);
    const name = String(data.get('name')).trim();
    const equipment = String(data.get('equipment')).toLowerCase();
    result.innerHTML = `<h3>Thanks, ${escapeHtml(name)}—this preview is ready.</h3><p>Your sample request for ${escapeHtml(equipment)} service was displayed only in this browser. Nothing was saved or sent.</p>`;
    result.hidden = false;
    result.focus();
  });

  function escapeHtml(value) {
    const node = document.createElement('span');
    node.textContent = value;
    return node.innerHTML;
  }

  document.querySelector('#year').textContent = new Date().getFullYear();
})();

