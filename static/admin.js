'use strict';
(() => {
  const toggle = document.querySelector('.menu-button');
  const sidebar = document.querySelector('.sidebar');
  const overlay = document.querySelector('.sidebar-overlay');
  function setSidebar(open) {
    sidebar?.classList.toggle('open', open);
    toggle?.setAttribute('aria-expanded', String(open));
    if (overlay) overlay.hidden = !open;
    if (open) sidebar?.querySelector('a')?.focus();
    else toggle?.focus();
  }
  toggle?.addEventListener('click', () => setSidebar(!sidebar.classList.contains('open')));
  overlay?.addEventListener('click', () => setSidebar(false));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && sidebar?.classList.contains('open')) setSidebar(false);
  });
  // Keep keyboard focus inside the navigation while the mobile overlay is open.
  sidebar?.addEventListener('keydown', event => {
    if (event.key !== 'Tab' || !sidebar.classList.contains('open')) return;
    const items = [...sidebar.querySelectorAll('a,button')];
    if (event.shiftKey && document.activeElement === items[0]) { event.preventDefault(); items.at(-1).focus(); }
    else if (!event.shiftKey && document.activeElement === items.at(-1)) { event.preventDefault(); items[0].focus(); }
  });
  window.matchMedia('(min-width:1001px)').addEventListener('change', event => {
    if (event.matches) { sidebar?.classList.remove('open'); if (overlay) overlay.hidden = true; toggle?.setAttribute('aria-expanded', 'false'); }
  });
  document.querySelectorAll('[data-confirm]').forEach(form => form.addEventListener('submit', event => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  }));
  document.querySelectorAll('[data-dismiss-toast]').forEach(button => button.addEventListener('click', () => button.closest('.toast').remove()));
  document.querySelectorAll('form.filter-grid select').forEach(select => select.addEventListener('change', () => select.form.requestSubmit()));
})();
