'use strict';
(() => {
  const tabs = [...document.querySelectorAll('[data-request-tab]')];
  const cards = [...document.querySelectorAll('[data-request-card]')];
  const empty = document.querySelector('[data-request-empty]');
  function filter(status, update = false) {
    const selected = tabs.find(tab => tab.dataset.requestTab === status) || tabs[0];
    if (!selected) return;
    status = selected.dataset.requestTab;
    tabs.forEach(tab => {
      tab.classList.toggle('current', tab === selected);
      if (tab === selected) tab.setAttribute('aria-current', 'true'); else tab.removeAttribute('aria-current');
    });
    let visible = 0;
    cards.forEach(card => { card.hidden = status !== 'all' && card.dataset.requestCard !== status; if (!card.hidden) visible++; });
    empty.hidden = visible > 0;
    empty.querySelector('[data-empty-title]').textContent = status === 'all' ? 'No requests yet' : `No ${status} requests`;
    if (update) {
      const url = new URL(location.href); url.searchParams.set('status', status); history.pushState({}, '', url);
    }
  }
  tabs.forEach(tab => tab.addEventListener('click', event => { event.preventDefault(); filter(tab.dataset.requestTab, true); }));
  window.addEventListener('popstate', () => filter(new URL(location.href).searchParams.get('status')));
  filter(new URL(location.href).searchParams.get('status'));

  document.querySelectorAll('[data-copy]').forEach(button => button.addEventListener('click', async () => {
    const feedback = document.querySelector('[data-copy-feedback]');
    try {
      if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(button.dataset.copy);
      else {
        const input = document.createElement('textarea'); input.value = button.dataset.copy;
        input.style.position = 'fixed'; input.style.opacity = '0'; document.body.append(input); input.select();
        const copied = document.execCommand('copy'); input.remove();
        if (!copied) throw new Error('Clipboard unavailable');
      }
      feedback.textContent = 'Contact detail copied.'; button.textContent = 'Copied';
      setTimeout(() => { button.textContent = button.getAttribute('aria-label') === 'Copy email address' ? 'Copy Email' : 'Copy'; feedback.textContent = ''; }, 2500);
    } catch (_) { feedback.textContent = 'Copy is unavailable. Select the contact detail and copy it manually.'; }
  }));

  const dialog = document.getElementById('response-dialog');
  if (!dialog) return;
  const form = dialog.querySelector('[data-response-form]');
  const accept = dialog.querySelector('[data-accept-fields]');
  const reject = dialog.querySelector('[data-reject-fields]');
  const checks = [...form.querySelectorAll('[data-contact-method]')];
  const feedback = form.querySelector('[data-response-feedback]');
  let opener;
  function syncFields() {
    checks.forEach(check => {
      const wrapper = form.querySelector(`[data-contact-field="${check.value}"]`);
      const input = wrapper.querySelector('input');
      wrapper.hidden = !check.checked; input.disabled = !check.checked || accept.hidden;
      input.required = check.checked && !accept.hidden; input.setCustomValidity('');
    });
    feedback.textContent = '';
  }
  checks.forEach(check => check.addEventListener('change', syncFields));
  document.querySelectorAll('[data-response]').forEach(button => button.addEventListener('click', () => {
    opener = button; form.reset();
    const accepting = button.dataset.response === 'accepted';
    accept.hidden = !accepting; reject.hidden = accepting;
    [accept, reject].forEach(section => section.querySelectorAll('input,select,textarea').forEach(input => { input.disabled = section.hidden; }));
    syncFields();
    form.action = `/requests/${Number(button.dataset.requestId)}/status`;
    form.elements.status.value = button.dataset.response;
    form.elements.add_contacts.value = button.dataset.addContacts || '0';
    dialog.querySelector('#response-title').textContent = button.dataset.addContacts ? 'Add contact information' : accepting ? 'Accept mentorship request' : 'Decline mentorship request';
    dialog.querySelector('[data-response-student]').textContent = `For ${button.dataset.studentName}`;
    form.querySelector('[data-confirm-response]').textContent = button.dataset.addContacts ? 'Share Contact Information' : accepting ? 'Confirm Acceptance' : 'Confirm Decline';
    dialog.showModal(); document.body.classList.add('modal-open');
  }));
  dialog.querySelectorAll('[data-close-response]').forEach(button => button.addEventListener('click', () => dialog.close()));
  dialog.addEventListener('close', () => { document.body.classList.remove('modal-open'); opener?.focus({ preventScroll: true }); });
  form.addEventListener('submit', event => {
    if (!accept.hidden && !checks.some(check => check.checked)) {
      event.preventDefault(); feedback.textContent = 'Select at least one communication method.'; checks[0].focus(); return;
    }
    const whatsapp = form.elements.shared_whatsapp;
    const linkedin = form.elements.shared_linkedin;
    if (!whatsapp.disabled) whatsapp.setCustomValidity(/^\+[1-9][0-9 ()-]{6,24}$/.test(whatsapp.value.trim()) && /^\d{8,15}$/.test(whatsapp.value.replace(/\D/g, '')) ? '' : 'Enter a valid number including country code, such as +91 9876543210.');
    if (!linkedin.disabled) linkedin.setCustomValidity(/^https:\/\/(www\.)?linkedin\.com\/in\/[A-Za-z0-9_%~-]+\/?$/.test(linkedin.value.trim()) ? '' : 'Enter a valid https://www.linkedin.com/in/ profile URL.');
    if (!form.reportValidity()) event.preventDefault();
  });
  form.querySelectorAll('input').forEach(input => input.addEventListener('input', () => input.setCustomValidity('')));
})();
