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

  const endpoint = 'https://api.github.com/repos/probable-panda/arcloop/contents/status.json?ref=live-status';
  const backup = 'https://raw.githubusercontent.com/probable-panda/arcloop/live-status/status.json';
  const refresh = el('refresh');
  const notice = el('notice');
  const ageLimit = 7 * 60 * 1000;
  const poll = 75000;
  let saved, start, inFlight = false, failed = false, cached = false;

  function valid(data) {
    const label = value => typeof value === 'string' && value.length > 0 && value.length <= 100;
    const date = value => label(value) && Number.isFinite(Date.parse(value));
    const item = value => value && label(value.name) && label(value.task);
    const list = values => Array.isArray(values) && values.length <= 30 &&
      values.every(value => value && label(value.name) && (value.post === undefined ||
        (label(value.post) && /^loop-\d{8}t\d{6}z-p\d+$/.test(value.post))));
    return data && data.version === 1 && date(data.checked) &&
      (data.waiting === null || label(data.waiting)) && item(data.upcoming) &&
      (data.current === null || (item(data.current) && label(data.current.phase) && date(data.current.started) &&
        (data.current.builder === undefined || label(data.current.builder)))) &&
      (data.fern === undefined || (data.fern && label(data.fern.task) && label(data.fern.phase) &&
        (data.fern.completed === null || Number.isSafeInteger(data.fern.completed)) &&
        (data.fern.verified === undefined || Number.isSafeInteger(data.fern.verified)) &&
        Number.isSafeInteger(data.fern.reports))) && list(data.repairs) && list(data.pending);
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
    const milestone = current && !['Repair', 'First build', 'Coverage review', 'Workflow trial'].includes(current.task);
    if (action === 'Building' && !milestone) action = current.task === 'Repair' ? 'Repairing' : 'Building first version';
    const builder = current?.builder && 'Builder ' + current.builder;
    el('phase').textContent = [action, milestone && current.task, platform, builder].filter(Boolean).join(' · ');
    start = current && document.createElement('time');
    if (start) {
      start.dateTime = current.started;
      start.title = new Date(current.started).toUTCString();
      el('phase').append(start);
    }
    const [next, target] = label(upcoming);
    el('upcoming').textContent = next;
    el('task').textContent = [upcoming.task, target].filter(Boolean).join(' · ');
    el('total').textContent = data.repairs.length;
    queue(el('repairs'), data.repairs);
    el('pending').hidden = !data.pending.length;
    queue(el('pending').querySelector('ul'), data.pending);
    el('fern').hidden = !data.fern;
    if (data.fern) {
      const {task, phase, completed, reports, verified} = data.fern;
      el('fern-task').textContent = task;
      el('fern-phase').textContent = [phase, completed && completed + ' milestones passed',
        verified !== undefined && verified + ' of 5 original checks verified',
        reports && reports + (reports === 1 ? ' report queued' : ' reports queued')].filter(Boolean).join(' · ');
    }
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
      if (start) {
        const began = new Date(start.dateTime);
        start.textContent = 'Started ' + (day.format(began) === day.format(new Date()) ? clock.format(began) : stamp(began));
      }
      el('checked').textContent = 'Updated ' + (stale ? stamp(date) : clock.format(date));
      el('checked').title = date.toUTCString();
      if (stale) warning = 'Updates are overdue. This is the last known queue.';
      else if (failed) warning = 'Refresh failed. Showing the last known queue while we retry.';
      else if (cached) warning = 'Showing the last known queue. Cached updates can lag by several minutes.';
      else if (saved.waiting) warning = saved.waiting;
      el('current-label').textContent = stale || failed || cached ? 'Last recorded' : saved.waiting ? 'On hold' : 'Working on';
    }
    panel.dataset.state = warning ? 'waiting' : saved ? 'live' : 'loading';
    if (notice.textContent !== warning) notice.textContent = warning;
    notice.hidden = !warning;
  }

  async function read(url, headers) {
    const request = new AbortController();
    const timeout = setTimeout(() => request.abort(), 8000);
    try {
      const response = await fetch(url, {
        credentials: 'omit', referrerPolicy: 'no-referrer', signal: request.signal, headers
      });
      if (!response.ok) throw Error('Status unavailable');
      const data = await response.json();
      if (!valid(data)) throw Error('Invalid status');
      return data;
    } finally {
      clearTimeout(timeout);
    }
  }

  async function update(manual = false) {
    if (inFlight || document.hidden) return;
    inFlight = true;
    refresh.setAttribute('aria-busy', 'true');
    try {
      // The raw file CDN can serve an old branch head even with a new query.
      // Keep scheduled requests below the unauthenticated API hourly limit.
      const slot = manual ? Date.now() : Math.floor(Date.now() / poll);
      let fallback = false;
      const data = await read(endpoint + '&check=' + slot, {Accept: 'application/vnd.github.raw+json'})
        .catch(() => { fallback = true; return read(backup); });
      cached = fallback || (saved && Date.parse(data.checked) < Date.parse(saved.checked));
      if (!saved || Date.parse(data.checked) >= Date.parse(saved.checked)) {
        // Keep keyboard focus on report links across heartbeat-only refreshes.
        if (!saved || ['current','upcoming','repairs','pending','fern'].some(k =>
          JSON.stringify(data[k]) !== JSON.stringify(saved[k]))) display(data);
        saved = data;
      }
      failed = false;
    } catch {
      failed = true;
    } finally {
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
