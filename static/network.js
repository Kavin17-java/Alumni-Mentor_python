'use strict';
(() => {
  // Keep initials visible underneath photos, including broken remote images.
  document.querySelectorAll('[data-profile-photo]').forEach(photo => {
    const fallback = () => { photo.hidden = true; };
    photo.addEventListener('error', fallback);
    if (photo.complete && photo.naturalWidth === 0) fallback();
  });

  const dashboard = document.querySelector('[data-profile-dashboard]');
  if (dashboard) {
    const nav = dashboard.querySelector('[data-profile-nav]');
    const tabs = [...nav.querySelectorAll('[data-profile-tab]')];
    const panels = [...dashboard.querySelectorAll('[data-profile-panel]')];
    nav.setAttribute('role', 'tablist');
    nav.setAttribute('aria-orientation', window.matchMedia('(max-width:700px)').matches ? 'horizontal' : 'vertical');
    tabs.forEach(tab => {
      tab.setAttribute('role', 'tab');
      tab.setAttribute('aria-controls', `section-${tab.dataset.profileTab}`);
    });
    panels.forEach(panel => { panel.setAttribute('role', 'tabpanel'); panel.setAttribute('aria-labelledby', `tab-${panel.dataset.profilePanel}`); panel.tabIndex = 0; });
    function selectSection(key, updateHistory = false, focus = false) {
      const selected = tabs.find(tab => tab.dataset.profileTab === key) || tabs[0];
      const section = selected.dataset.profileTab;
      tabs.forEach(tab => {
        const active = tab === selected;
        tab.setAttribute('aria-selected', String(active));
        tab.tabIndex = active ? 0 : -1;
        if (active) tab.setAttribute('aria-current', 'page'); else tab.removeAttribute('aria-current');
      });
      panels.forEach(panel => { panel.hidden = panel.dataset.profilePanel !== section; });
      if (updateHistory) {
        const url = new URL(window.location.href);
        url.searchParams.set('section', section);
        window.history.pushState({ section }, '', url);
      }
      if (focus) { selected.focus({ preventScroll: true }); selected.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' }); }
    }
    tabs.forEach((tab, index) => {
      tab.addEventListener('click', event => { event.preventDefault(); selectSection(tab.dataset.profileTab, true); });
      tab.addEventListener('keydown', event => {
        const horizontal = nav.getAttribute('aria-orientation') === 'horizontal';
        let next;
        if (event.key === 'Home') next = 0;
        else if (event.key === 'End') next = tabs.length - 1;
        else if (event.key === (horizontal ? 'ArrowRight' : 'ArrowDown')) next = (index + 1) % tabs.length;
        else if (event.key === (horizontal ? 'ArrowLeft' : 'ArrowUp')) next = (index - 1 + tabs.length) % tabs.length;
        if (next !== undefined) { event.preventDefault(); selectSection(tabs[next].dataset.profileTab, true, true); }
        if (event.key === ' ') { event.preventDefault(); selectSection(tab.dataset.profileTab, true); }
      });
    });
    dashboard.querySelectorAll('[data-section-link]').forEach(link => link.addEventListener('click', event => {
      event.preventDefault(); selectSection(link.dataset.sectionLink, true, true);
    }));
    window.addEventListener('popstate', () => selectSection(new URL(window.location.href).searchParams.get('section') || 'overview'));
    window.matchMedia('(max-width:700px)').addEventListener('change', event => nav.setAttribute('aria-orientation', event.matches ? 'horizontal' : 'vertical'));
    selectSection(new URL(window.location.href).searchParams.get('section') || 'overview');
  }

  const dialog = document.getElementById('mentorship-dialog');
  if (!dialog) return;
  const form = dialog.querySelector('[data-mentorship-form]');
  const message = dialog.querySelector('[data-message-input]');
  const counter = dialog.querySelector('[data-message-count]');
  const feedback = dialog.querySelector('[data-modal-feedback]');
  const send = dialog.querySelector('[data-send-request]');
  const originalSendText = send.textContent;
  let opener;
  let submitting = false;
  const initials = name => name.split(/\s+/).filter(Boolean).filter((_, i, parts) => i === 0 || i === parts.length - 1).map(part => part[0]).join('').toUpperCase();
  document.addEventListener('click', event => {
    const trigger = event.target.closest('[data-request-mentor]');
    if (!trigger) return;
    if (submitting) return;
    // Older browsers can still use the dedicated page's non-JavaScript form.
    if (typeof dialog.showModal !== 'function') { window.location.href = `/alumni/${Number(trigger.dataset.requestMentor)}`; return; }
    opener = trigger;
    form.reset(); feedback.textContent = ''; counter.textContent = '0 / 500';
    dialog.querySelector('[data-modal-alumni-id]').value = trigger.dataset.requestMentor;
    dialog.querySelector('[data-modal-name]').textContent = trigger.dataset.mentorName;
    dialog.querySelector('[data-modal-initials]').textContent = initials(trigger.dataset.mentorName);
    dialog.querySelector('[data-modal-employment]').textContent = [trigger.dataset.mentorDesignation, trigger.dataset.mentorCompany].filter(Boolean).join(' · ');
    dialog.showModal(); document.body.classList.add('modal-open'); message.focus();
  });
  const closeButtons = [...dialog.querySelectorAll('[data-close-modal]')];
  closeButtons.forEach(button => button.addEventListener('click', () => { if (!submitting) dialog.close(); }));
  dialog.addEventListener('cancel', event => { if (submitting) event.preventDefault(); });
  dialog.addEventListener('close', () => { document.body.classList.remove('modal-open'); if (opener?.isConnected) opener.focus(); });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog || submitting) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  });
  message.addEventListener('input', () => {
    counter.textContent = `${message.value.length} / 500`;
    message.setCustomValidity(''); feedback.textContent = '';
  });
  form.addEventListener('submit', async event => {
    if (!window.fetch || !window.FormData) return; // Standard Flask form POST remains available.
    event.preventDefault();
    if (submitting) return;
    message.setCustomValidity(message.value.trim() ? '' : 'Enter a message before sending your request.');
    if (!form.reportValidity()) return;
    submitting = true; send.disabled = true; send.textContent = 'Sending…'; feedback.textContent = '';
    closeButtons.forEach(button => { button.disabled = true; });
    const alumniId = form.elements.alumni_id.value;
    try {
      const response = await fetch(form.action, { method: 'POST', body: new FormData(form), headers: { 'X-Requested-With': 'XMLHttpRequest' }, credentials: 'same-origin' });
      const isJSON = (response.headers.get('content-type') || '').includes('application/json');
      const result = isJSON ? await response.json() : null;
      if (!response.ok || !result) {
        feedback.textContent = result?.message || (response.status === 400 || response.status === 403 ? 'Your session may have expired. Refresh the page and try again.' : 'The request could not be sent. Please try again.');
        return;
      }
      document.querySelectorAll('[data-request-mentor]').forEach(button => {
        if (button.dataset.requestMentor !== alumniId) return;
        const status = document.createElement('a'); status.className = 'request-status pending'; status.href = result.requests_url; status.dataset.requestStatus = alumniId; status.textContent = 'Request pending';
        if (opener === button) opener = status;
        button.replaceWith(status);
      });
      const notice = document.createElement('p'); notice.className = 'network-toast success'; notice.textContent = 'Mentorship request sent. You can follow its status in Mentorship Requests.';
      document.querySelector('.network-notifications').append(notice);
      dialog.close();
    } catch (_) {
      feedback.textContent = 'Connection interrupted. Check Mentorship Requests before trying again; your request may have been received.';
    } finally {
      submitting = false; send.disabled = false; send.textContent = originalSendText;
      closeButtons.forEach(button => { button.disabled = false; });
    }
  });
})();
