// Exercise the actual reader with changing network and clock conditions.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ids = {};
const element = () => ({
  dataset: {}, append() {}, replaceChildren(...items) { this.children = items; },
  setAttribute() {}, removeAttribute() {}, querySelector: element,
  addEventListener(type, callback) { this[type] = callback; }
});
const document = {
  addEventListener() {}, querySelectorAll() { return []; }, createElement: element,
  getElementById(id) { return ids[id] ??= element(); }
};
const sample = seconds => ({
  version: 1, checked: new Date(Date.now() - seconds * 1000).toISOString(),
  current: { name: 'Echo Vault', task: 'First build', phase: 'Building', started: new Date().toISOString() },
  upcoming: { name: 'Animation', task: 'First build' }, repairs: [], pending: [], waiting: null
});
let primary = sample(10), cached = null;
async function fetch(url, options) {
  assert.equal(options.credentials, 'omit');
  const value = url.startsWith('https://api.github.com/') ? primary : cached;
  return {ok: !!value, json: async () => value};
}
vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'), {
  fetch, AbortController, document, setTimeout, clearTimeout, setInterval() {}
});
async function test() {
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(ids.live.dataset.state, 'live');
  primary = null;
  cached = {...sample(240), current: null};
  await ids.refresh.click();
  assert.equal(ids.current.textContent, 'Echo Vault');
  assert.equal(ids['current-label'].textContent, 'Last recorded');
  assert.match(ids.notice.textContent, /Cached/);
  cached = null;
  await ids.refresh.click();
  assert.match(ids.notice.textContent, /failed/);
  primary = {...sample(1), waiting: 'Waiting for a provider'};
  await ids.refresh.click();
  assert.equal(ids.notice.textContent, primary.waiting);
  primary = sample(0);
  await ids.refresh.click();
  assert.equal(ids.live.dataset.state, 'live');
  assert(ids.notice.hidden);
  primary = sample(-1);
  primary.current.task = 'Repair';
  primary.current.builder = 'Gemini 4 Neon High';
  await ids.refresh.click();
  assert.equal(ids.phase.textContent, 'Repairing · Builder Gemini 4 Neon High');
  primary = sample(-2);
  primary.current.task = 'A scanner written in Fern';
  await ids.refresh.click();
  assert.equal(ids.phase.textContent, 'Building · A scanner written in Fern');
  primary = sample(-3);
  primary.fern = {task:'A native compiler on ARM64',phase:'Independent review',completed:5,reports:1};
  await ids.refresh.click();
  assert(!ids.fern.hidden);
  assert.equal(ids.current.textContent, 'Echo Vault');
  assert.equal(ids['fern-task'].textContent, primary.fern.task);
  assert.equal(ids['fern-phase'].textContent, 'Independent review · 5 milestones passed · 1 report queued');
  primary = {...primary, fern:{...primary.fern, phase:'Building', verified:4}};
  await ids.refresh.click();
  assert.match(ids['fern-phase'].textContent, /^Building .* 4 of 5 original checks verified/);
  primary = {...primary, fern:undefined};
  await ids.refresh.click();
  assert(ids.fern.hidden);
}
test().catch(error => { console.error(error); process.exitCode = 1; });
