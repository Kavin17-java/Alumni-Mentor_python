'use strict';
(() => {
  document.querySelectorAll('[data-collection]').forEach(collection => {
    const rows = collection.querySelector('[data-rows]');
    collection.querySelector('[data-add-row]').addEventListener('click', () => {
      if (rows.children.length >= 30) { window.alert('Use at most 30 entries per collection.'); return; }
      rows.append(collection.querySelector('template').content.cloneNode(true));
      rows.lastElementChild.querySelector('input')?.focus();
    });
    collection.addEventListener('click', event => {
      const button = event.target.closest('[data-remove-row]');
      if (button) { button.closest('.repeat-row').remove(); collection.querySelector('[data-add-row]').focus(); }
    });
  });
  document.querySelectorAll('[data-skills-source]').forEach(source => {
    const editor = source.closest('label').nextElementSibling;
    editor.hidden = false;
    const tags = editor.querySelector('[data-tags]');
    const input = editor.querySelector('[data-skill-input]');
    const skills = () => [...new Set(source.value.split(',').map(s => s.trim()).filter(Boolean))];
    function render() {
      tags.replaceChildren();
      skills().forEach(skill => {
        const tag = document.createElement('span'); tag.className = 'tag'; tag.textContent = skill;
        const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = '×'; remove.setAttribute('aria-label', `Remove ${skill}`);
        remove.addEventListener('click', () => { source.value = skills().filter(s => s !== skill).join(', '); render(); input.focus(); });
        tag.append(remove); tags.append(tag);
      });
    }
    function add() {
      const updated = [...new Set([...skills(), ...input.value.split(',').map(s => s.trim()).filter(Boolean)])];
      if (updated.length > 50 || updated.some(s => s.length > 100)) { input.setCustomValidity('Use up to 50 skills, each under 100 characters.'); input.reportValidity(); return; }
      input.setCustomValidity(''); source.value = updated.join(', '); input.value = ''; render();
    }
    input.addEventListener('input', () => input.setCustomValidity(''));
    input.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ',') { event.preventDefault(); add(); } });
    editor.querySelector('[data-add-skill]').addEventListener('click', add);
    source.addEventListener('input', render);
    source.form.addEventListener('submit', add);
    render();
  });
  document.querySelectorAll('form').forEach(form => {
    const password = form.querySelector('[name="password"]');
    const confirmation = form.querySelector('[name="confirm_password"]');
    if (!password || !confirmation) return;
    const matching = () => confirmation.setCustomValidity(confirmation.value === password.value ? '' : 'Passwords do not match.');
    password.addEventListener('input', matching); confirmation.addEventListener('input', matching);
    form.querySelector('[data-toggle-password]')?.addEventListener('click', event => {
      const show = password.type === 'password';
      password.type = confirmation.type = show ? 'text' : 'password';
      event.currentTarget.textContent = show ? 'Hide passwords' : 'Show passwords';
      event.currentTarget.setAttribute('aria-pressed', String(show));
    });
  });

  const wizard = document.querySelector('[data-wizard]');
  if (!wizard) return;
  wizard.noValidate = true;
  const steps = [...wizard.querySelectorAll('[data-step]')];
  const indicators = [...wizard.querySelectorAll('[data-step-indicator]')];
  const previous = wizard.querySelector('[data-previous]');
  const next = wizard.querySelector('[data-next]');
  const create = wizard.querySelector('[data-create]');
  let current = 0;
  function valid(index) {
    const invalid = [...steps[index].querySelectorAll('input,textarea,select')].find(field => !field.checkValidity());
    if (invalid) { show(index, false); invalid.reportValidity(); return false; }
    return true;
  }
  function appendValue(container, label, value) {
    if (!value) return;
    const item = document.createElement('p'); item.className = 'preview-item';
    const title = document.createElement('strong'); title.textContent = label;
    const text = document.createElement('span'); text.textContent = value;
    item.append(title, text); container.append(item);
  }
  function preview() {
    const target = wizard.querySelector('[data-profile-preview]'); target.replaceChildren();
    const header = document.createElement('div'); header.className = 'preview-header';
    const photo = wizard.elements.photo_url.value;
    if (/^https?:\/\//i.test(photo)) { const img = document.createElement('img'); img.src = photo; img.alt = ''; img.referrerPolicy = 'no-referrer'; header.append(img); }
    const identity = document.createElement('div'); const name = document.createElement('h2'); name.textContent = wizard.elements.name.value;
    identity.append(name); appendValue(identity, 'Email address', wizard.elements.email.value); header.append(identity); target.append(header);
    steps.slice(0, 4).forEach(step => {
      const group = document.createElement('section'); group.className = 'preview-group';
      const title = document.createElement('h3'); title.textContent = step.querySelector('h2').textContent; group.append(title);
      step.querySelectorAll('input,textarea,select').forEach(field => {
        if (['password','confirm_password','name','email','photo_url'].includes(field.name) || !field.name || field.name.endsWith('[]') || field.type === 'checkbox') return;
        const label = field.closest('label')?.childNodes[0]?.textContent.trim() || field.name;
        appendValue(group, label === 'Batch year' ? 'Batch' : label, field.name === 'graduation_year' && field.value ? `Batch of ${field.value}` : field.value);
      });
      const checked = [...step.querySelectorAll('[name="mentorship_areas"]:checked')].map(field => field.value).join(', ');
      appendValue(group, 'Mentorship areas', checked);
      step.querySelectorAll('[data-collection]').forEach(collection => {
        const entries = [...collection.querySelectorAll('[data-rows] .repeat-row')];
        if (!entries.length) return;
        const title = document.createElement('h3'); title.textContent = collection.querySelector('h3').textContent; group.append(title);
        entries.forEach(entry => { const row = document.createElement('div'); row.className = 'preview-row'; entry.querySelectorAll('input').forEach(field => appendValue(row, field.closest('label').childNodes[0].textContent.trim(), field.value)); group.append(row); });
      });
      target.append(group);
    });
  }
  function show(index, focus = true) {
    current = index;
    steps.forEach((step, i) => { step.hidden = i !== index; });
    indicators.forEach((item, i) => {
      item.classList.toggle('current', i === index); item.classList.toggle('complete', i < index);
      const button = item.querySelector('button'); if (i === index) button.setAttribute('aria-current', 'step'); else button.removeAttribute('aria-current');
    });
    previous.hidden = index === 0; next.hidden = index === 4; create.hidden = index !== 4;
    wizard.querySelector('[data-step-announcement]').textContent = `Step ${index + 1} of 5`;
    if (index === 4) preview();
    if (focus) { const heading = steps[index].querySelector('h2'); heading.tabIndex = -1; heading.focus(); }
  }
  function go(index) {
    if (index > current) { for (let i = 0; i < index; i++) if (!valid(i)) return; }
    show(index);
  }
  previous.addEventListener('click', () => go(current - 1));
  next.addEventListener('click', () => go(current + 1));
  wizard.querySelectorAll('[data-goto-step]').forEach(button => button.addEventListener('click', () => go(Number(button.dataset.gotoStep))));
  wizard.addEventListener('submit', event => {
    for (let i = 0; i < 4; i++) { if (!valid(i)) { event.preventDefault(); return; } }
    if (current !== 4) { event.preventDefault(); go(Math.min(4, current + 1)); }
  });
  show(0, false);
})();
