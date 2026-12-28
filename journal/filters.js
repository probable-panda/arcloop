const form = document.querySelector('#filters');
const fields = [...form.querySelectorAll('select')];
const entries = [...document.querySelectorAll('[data-post]')];
const clear = document.querySelector('#clear');
const status = document.querySelector('#status');

function render() {
  const query = new URLSearchParams(location.search);
  for (const field of fields) {
    field.value = query.get(field.name) || '';
    if (field.selectedIndex < 0) field.selectedIndex = 0;
  }
  clear.hidden = fields.every(field => !field.value);
  let visible = 0;
  for (const entry of entries) {
    const tags = JSON.parse(entry.dataset.post);
    entry.hidden = !fields.every(field => !field.value || tags[field.name].includes(field.value));
    if (!entry.hidden) visible++;
  }
  status.textContent = visible + (visible === 1 ? ' entry' : ' entries');
  document.querySelector('#empty').hidden = visible !== 0;
}

function navigate(params) {
  const url = new URL(location.href);
  url.search = params.toString();
  history.pushState(null, '', url);
  render();
}
form.addEventListener('change', () => {
  const query = new URLSearchParams();
  for (const field of fields) if (field.value) query.set(field.name, field.value);
  navigate(query);
});
form.addEventListener('submit', event => event.preventDefault());
clear.addEventListener('click', () => {
  navigate(new URLSearchParams());
  fields[0].focus();
});
window.addEventListener('popstate', render);
render();
form.hidden = false;
