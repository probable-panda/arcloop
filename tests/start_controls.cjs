// Exercise the shipped script against the actual catalog without browser dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const read = file => fs.readFileSync(path.join(process.argv[2], file), 'utf8');
const html = read('index.html');
const base = html.match(/data-base="([^"]+)"/)[1];
const options = Array.from(html.matchAll(/<option value="([^"]+)"/g), m => ({value: m[1]}));
assert.match(html, /<script src="start\.js"><\/script>/);
assert.equal(base, process.argv[3]);
assert.deepEqual(options.map(item => item.value), ['custom', ...process.argv.slice(4)]);

function launch(search) {
  const ids = {};
  for (const [, id] of html.matchAll(/\bid="([^"]+)"/g)) {
    ids[id] = {value: '', addEventListener(key, fn) { this[key] = fn; }};
  }
  Object.assign(ids.catalog, {options, value: options[0].value});
  ids.prompt.dataset = {base};
  const state = {ids, history: []};
  const context = {
    URL, URLSearchParams,
    location: {search, pathname: '/arcloop/start/'},
    document: {getElementById: id => ids[id]},
    history: {replaceState: (_, title, url) => state.history.push(url)},
    navigator: {clipboard: {writeText: text => { state.clipboard = text; }}},
    window: {getSelection: () => ({selectAllChildren: node => { state.selected = node; }})}
  };
  vm.runInNewContext(read('start.js'), context);
  return {state, context};
}

async function test() {
  for (const {value} of options.slice(1)) {
    const {state} = launch('?brief=' + value);
    const {brief, copy, starter} = state.ids;
    assert.equal(state.ids.custom.hidden, true);
    assert.equal(brief.hidden, false);
    assert.equal(brief.href, 'briefs/' + value + '.txt');
    assert.ok(read(brief.href).trim());
    assert.equal(starter.hidden, value !== 'triage');
    assert.equal(copy.disabled, false);
    await copy.click();
    assert.equal(state.clipboard,
      'Apply the ArcLoop workflow at ' + base + 'workflow.txt to build the product in ' +
      base + brief.href + ' end to end.');
  }
  const {state, context} = launch('?brief=../unknown');
  const {link, copy, prompt, catalog, notice} = state.ids;
  assert.equal(catalog.value, 'custom');
  for (const invalid of ['', 'https://', 'http://example.org', 'https://u:p@example.org', 'https://a b/']) {
    link.value = invalid;
    link.input();
    assert.equal(copy.disabled, true);
    assert.ok(prompt.textContent.includes('<brief URL>'));
  }
  link.value = 'https://example.org/docs/brief?format=text#scope';
  link.input();
  assert.equal(copy.disabled, false);
  assert.deepEqual(state.history, []);
  await copy.click();
  assert.ok(state.clipboard.includes(link.value));
  catalog.value = 'inventory';
  catalog.change();
  assert.ok(!prompt.textContent.includes(link.value));
  catalog.value = 'custom';
  catalog.change();
  assert.equal(state.ids.custom.hidden, false);
  assert.equal(state.ids.brief.hidden, true);
  assert.deepEqual(state.history, ['/arcloop/start/?brief=inventory', '/arcloop/start/']);
  context.navigator.clipboard = undefined;
  prompt.focus = () => {};
  await copy.click();
  assert.equal(state.selected, prompt);
  assert.match(notice.textContent, /selected/);
}
test().catch(error => { console.error(error); process.exitCode = 1; });
