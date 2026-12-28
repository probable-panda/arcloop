#!/usr/bin/env node
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const { createHash, randomUUID } = require('node:crypto')
let games, key, approved
const [mode, directory = '.'] = process.argv.slice(2)
const root = fs.realpathSync(directory)
const output = path.join(root, 'browser-evidence')
const hash = bytes => createHash('sha256').update(bytes).digest('hex')
const scope = {
  version: 1, target: 'Headless Chromium, intercepted local assets, synthetic Playwright keyboard',
  coverage: 'Ordinary web entry, focus, first key, changed rendered frames and named routes. State read only for assertions.',
  limits: 'No native or visible desktop, physical input, file URL, human playtest, formal review or acceptance.',
  viewport: { width: 1200, height: 800 }
}

// Only read normal files at the exact pinned paths. Replay these same in-memory bytes.
function read(base, name) {
  const file = path.join(base, name)
  assert.equal(fs.realpathSync(file), file, 'Unexpected link: ' + name)
  assert(fs.statSync(file).isFile(), 'Expected file: ' + name)
  return fs.readFileSync(file)
}
function write(name, data) {
  const tmp = path.join(output, '.' + randomUUID())
  fs.writeFileSync(tmp, data, { flag: 'wx' })
  fs.renameSync(tmp, path.join(output, name))
}
function inputs() {
  const files = {}
  for (const [name, digest] of Object.entries(approved)) {
    files[name] = read(root, name)
    assert.equal(hash(files[name]), digest, 'Unreviewed input: ' + name)
  }
  return files
}
function metadata() {
  return { ...scope, inputsSha256: approved, harnessSha256: Object.fromEntries(
    ['verify.cjs', 'scenarios.cjs', 'approved.json'].map(f => [f, hash(read(__dirname, f))])) }
}
function validate(step, actual, id, i) {
  const observed = Object.fromEntries(Object.keys(step[1]).map(k => [k, actual[k]]))
  assert.deepEqual(observed, step[1], id + ' checkpoint ' + i + ' after ' + step[0])
}

async function play(browser, spec, files) {
  const { id, scripts, plan } = spec
  const context = await browser.newContext({ viewport: scope.viewport, offline: true,
    serviceWorkers: 'block', acceptDownloads: false })
  try {
    const origin = 'https://arcloop.invalid/'
    const assets = ['index.html', ...scripts]
    if (spec.extra.includes('beacon.png')) assets.push('beacon.png')
    const errors = [], loaded = new Set()
    await context.routeWebSocket('**/*', socket => { errors.push('WebSocket'); return socket.close() })
    await context.route('**/*', route => {
      const name = assets.find(f => origin + f === route.request().url())
      if (!name || route.request().method() !== 'GET') {
        errors.push('Unapproved request')
        return route.abort()
      }
      loaded.add(name)
      return route.fulfill({
        body: files[id + '/web/' + name],
        contentType: name.endsWith('.js') ? 'text/javascript' : name.endsWith('.png') ? 'image/png' : 'text/html',
        headers: { 'content-security-policy': "default-src 'none'; script-src 'self' 'unsafe-inline'; img-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'" }
      })
    })
    const page = await context.newPage()
    page.setDefaultTimeout(8000)
    page.on('pageerror', e => errors.push(e.message))
    page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()) })
    await page.goto(origin + 'index.html')
    for (const name of ['index.html', ...scripts]) assert(loaded.has(name), 'Not loaded: ' + name)
    assert(await page.locator('canvas').isVisible(), 'Missing canvas')
    assert(await page.evaluate(() => document.hasFocus()), 'Missing initial keyboard focus')
    const trace = []
    for (const step of plan()) {
      const [keys, , shot] = step
      for (const c of keys) await page.keyboard.press(key(c))
      const actual = await page.evaluate(spec.read)
      validate(step, actual, id, trace.length)
      trace.push({ keys, actual })
      if (shot) write(id + '-' + shot + '.png', await page.screenshot())
      assert.deepEqual(errors, [])
    }
    write(id + '.json', JSON.stringify(trace) + '\n')
  } finally { await context.close() }
}

// Re-evaluate all checkpoints and recompute every evidence digest from disk.
function evidence(files) {
  return games.map(({ id, plan }) => {
    const steps = [...plan()], trace = read(output, id + '.json'), records = JSON.parse(trace)
    assert.equal(records.length, steps.length)
    const pngSha256 = {}
    let keys = 0
    steps.forEach((step, i) => {
      assert.equal(records[i].keys, step[0])
      keys += step[0].length
      validate(step, records[i].actual, id, i)
      if (step[2]) {
        const name = id + '-' + step[2] + '.png', png = read(output, name)
        assert(png.length > 1024 && png.toString('hex', 0, 8) === '89504e470d0a1a0a' &&
          png.readUInt32BE(16) === scope.viewport.width && png.readUInt32BE(20) === scope.viewport.height, 'Invalid screenshot: ' + name)
        pngSha256[name] = hash(png)
      }
    })
    assert.equal(new Set(Object.values(pngSha256)).size, Object.keys(pngSha256).length, 'Unchanged screenshots')
    return { id, source: files[id + '/source-id.txt'].toString().trim(), keys, checkpoints: steps.length,
      traceSha256: hash(trace), pngSha256 }
  })
}
async function main() {
  assert(['run', 'check'].includes(mode), 'Usage: node verify.cjs run|check [directory]')
  if (mode === 'run') fs.mkdirSync(output, { recursive: true })
  assert.equal(fs.realpathSync(output), output, 'Unexpected output link')
  if (mode === 'run') {
    // Invalidate a previous success before preflight or browser startup.
    write('receipt.json', '{"status":"incomplete"}\n')
  }
  const plans = require('./scenarios.cjs')
  games = plans.games
  key = plans.key
  approved = require('./approved.json')
  if (mode === 'run') {
    const files = inputs(), config = metadata()
    const modulePath = process.env.PLAYWRIGHT_DIR || 'playwright'
    const { chromium } = require(modulePath)
    const playwright = require(modulePath + '/package.json').version
    const browser = await chromium.launch({ headless: true, chromiumSandbox: true,
      executablePath: process.env.CHROMIUM_PATH,
      args: ['--disable-background-networking', '--disable-sync', '--disable-component-update',
        '--host-resolver-rules=MAP * ~NOTFOUND', '--no-proxy-server'] })
    try {
      for (const spec of games) await play(browser, spec, files)
    } finally { await browser.close() }
    assert.deepEqual(metadata(), config)
    const receipt = { status: 'pass', completed: new Date().toISOString(), chromium: browser.version(),
      playwright, node: process.version, config, games: evidence(inputs()) }
    write('receipt.json', JSON.stringify(receipt, null, 2) + '\n')
  }
  const receipt = JSON.parse(read(output, 'receipt.json'))
  assert.equal(receipt.status, 'pass')
  assert(receipt.chromium && receipt.playwright && receipt.node && Date.parse(receipt.completed))
  assert.deepEqual(receipt.config, metadata())
  assert.deepEqual(receipt.games, evidence(inputs()))
  console.log(mode === 'run' ? 'Browser routes passed' : 'Saved receipt verified', receipt.completed)
  for (const { id, keys, checkpoints, pngSha256 } of receipt.games)
    console.log(id, keys, 'keys,', checkpoints, 'checkpoints,', Object.keys(pngSha256).length, 'frames')
}
main().catch(error => { console.error(error); process.exitCode = 1 })
