(() => {
  const element = id => document.getElementById(id);
  const catalog = element('catalog');
  const input = element('link');
  const prompt = element('prompt');
  const copy = element('copy');
  const notice = element('notice');
  const base = prompt.dataset.base;

  function ownBrief() {
    const value = input.value.trim();
    if (!/^https:\/\//i.test(value) || /[\s<>\\]/.test(value)) return '';
    try {
      const url = new URL(value);
      return url.username || url.password ? '' : url.href;
    } catch {
      return '';
    }
  }

  function render() {
    const key = catalog.value;
    const custom = key === 'custom';
    const file = 'briefs/' + key + '.txt';
    const url = custom ? ownBrief() : base + file;
    element('custom').hidden = !custom;
    element('starter').hidden = key !== 'triage';
    element('brief').hidden = custom;
    if (!custom) element('brief').href = file;
    copy.disabled = !url;
    notice.textContent = !url && input.value ? 'Enter an HTTPS link without credentials.' : '';
    prompt.textContent = 'Apply the ArcLoop workflow at ' + base + 'workflow.txt to build the product in ' +
      (url || '<brief URL>') + ' end to end.';
  }

  const requested = new URLSearchParams(location.search).get('brief');
  if ([...catalog.options].some(option => option.value === requested)) catalog.value = requested;
  catalog.addEventListener('change', () => {
    const key = catalog.value;
    history.replaceState(null, '', location.pathname + (key === 'custom' ? '' : '?brief=' + key));
    render();
  });
  input.addEventListener('input', render);
  copy.addEventListener('click', async () => {
    const text = prompt.textContent;
    try {
      await navigator.clipboard.writeText(text);
      if (prompt.textContent === text) notice.textContent = 'Copied';
    } catch {
      if (prompt.textContent !== text) return;
      prompt.focus();
      window.getSelection().selectAllChildren(prompt);
      notice.textContent = 'Text selected. Use Copy.';
    }
  });
  render();
})();
