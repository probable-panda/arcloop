(() => {
  const day = new Intl.DateTimeFormat('en-US', { day: 'numeric', month: 'short', year: 'numeric' });
  const clock = new Intl.DateTimeFormat('en-US', { hour: 'numeric', minute: '2-digit', timeZoneName: 'short' });
  const stamp = date => day.format(date) + ' · ' + clock.format(date);
  for (const time of document.querySelectorAll('time[data-published]')) {
    const date = new Date(time.dateTime);
    time.title = date.toUTCString();
    time.textContent = stamp(date);
  }

  const el = id => document.getElementById(id);
  const panel = el('live');
  if (!panel) return;

  const endpoint = 'https://raw.githubusercontent.com/probable-panda/arcloop/live-status/status.json';
  const refresh = el('refresh');
  const notice = el('notice');
  const ageLimit = 7 * 60 * 1000;
  const poll = 30000;
  let saved, inFlight = false, failed = false;

  function valid(data) {
    const label = value => typeof value === 'string' && value.length > 0 && value.length <= 100;
    const date = value => label(value) && Number.isFinite(Date.parse(value));
    const item = value => value && label(value.name) && label(value.task);
    const list = values => Array.isArray(values) && values.length <= 30 &&
      values.every(value => value && label(value.name) && (value.post === undefined ||
        (label(value.post) && /^loop-\d{8}t\d{6}z-p\d+$/.test(value.post))));
    return data && data.version === 1 && date(data.checked) &&
      (data.waiting === null || label(data.waiting)) && item(data.upcoming) &&
      (data.current === null || (item(data.current) && label(data.current.phase) && date(data.current.started))) &&
      list(data.repairs) && list(data.pending);
  }

  function queue(list, values) {
    const nodes = (values.length ? values : [{name: 'None waiting'}]).map(value => {
      const li = document.createElement('li');
      if (value.post) {
        const a = document.createElement('a');
        a.href = value.post + '/';
        a.textContent = value.name;
        li.append(a);
      } else li.textContent = value.name;
      return li;
    });
    list.replaceChildren(...nodes);
  }

  function display(data) {
    const {current, upcoming} = data;
    const label = item => item.task === 'Workflow trial' ? [item.name] : item.name.split(' · ');
    const [subject, platform] = current ? label(current) : ['Between runs'];
    el('current').textContent = subject;
    let action = current?.phase;
    if (action === 'Building') action = current.task === 'Repair' ? 'Repairing' : 'Building first version';
    el('phase').textContent = [action, platform].filter(Boolean).join(' · ');
    if (current) {
      const start = document.createElement('time');
      start.dateTime = current.started;
      const date = new Date(current.started);
      start.textContent = 'Started ' + (day.format(date) === day.format(new Date()) ? clock.format(date) : stamp(date));
      start.title = date.toUTCString();
      el('phase').append(start);
    }
    const [next, target] = label(upcoming);
    el('upcoming').textContent = next;
    el('task').textContent = [upcoming.task, target].filter(Boolean).join(' · ');
    el('total').textContent = data.repairs.length;
    queue(el('repairs'), data.repairs);
    el('pending').hidden = !data.pending.length;
    queue(el('pending').querySelector('ul'), data.pending);
    el('work').hidden = false;
  }

  function freshness() {
    let warning = '';
    const date = saved && new Date(saved.checked);
    const age = date && Date.now() - date;
    const stale = saved && (age > ageLimit || age < -60000);
    if (!saved) {
      el('checked').textContent = failed ? 'Unavailable' : 'Checking for updates…';
      if (failed) warning = 'The status feed could not be reached. We’ll try again automatically.';
    } else {
      el('checked').textContent = 'Updated ' + (stale ? stamp(date) : clock.format(date));
      el('checked').title = date.toUTCString();
      if (stale) warning = 'Updates are overdue. This is the last known queue.';
      else if (failed) warning = 'Refresh failed. Showing the last known queue while we retry.';
      else if (saved.waiting) warning = saved.waiting;
      el('current-label').textContent = stale || failed ? 'Last recorded' : saved.waiting ? 'On hold' : 'Working on';
    }
    panel.dataset.state = warning ? 'waiting' : saved ? 'live' : 'loading';
    if (notice.textContent !== warning) notice.textContent = warning;
    notice.hidden = !warning;
  }

  async function update(manual = false) {
    if (inFlight || document.hidden) return;
    inFlight = true;
    refresh.setAttribute('aria-busy', 'true');
    const request = new AbortController();
    const timeout = setTimeout(() => request.abort(), 10000);
    try {
      // A shared cache key per interval avoids the five-minute raw file cache.
      const slot = manual ? Date.now() : Math.floor(Date.now() / poll);
      const response = await fetch(endpoint + '?check=' + slot, {
        credentials: 'omit', referrerPolicy: 'no-referrer', signal: request.signal
      });
      if (!response.ok) throw Error('Status unavailable');
      const data = await response.json();
      if (!valid(data)) throw Error('Invalid status');
      if (!saved || Date.parse(data.checked) >= Date.parse(saved.checked)) {
        // Keep keyboard focus on report links across heartbeat-only refreshes.
        if (!saved || ['current','upcoming','repairs','pending'].some(k =>
          JSON.stringify(data[k]) !== JSON.stringify(saved[k]))) display(data);
        saved = data;
      }
      failed = false;
    } catch {
      failed = true;
    } finally {
      clearTimeout(timeout);
      inFlight = false;
      refresh.removeAttribute('aria-busy');
      freshness();
    }
  }

  refresh.hidden = false;
  refresh.addEventListener('click', () => update(true));
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { freshness(); update(); } });
  setInterval(() => { if (!document.hidden) { freshness(); update(); } }, poll);
  freshness();
  update();
})();
