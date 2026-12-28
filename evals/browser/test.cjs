// Receipt controls, using only disposable copies of verified inputs and outputs.
const assert = require('node:assert/strict')
const { spawnSync } = require('node:child_process')
const fs = require('node:fs')
const path = require('node:path')

const base = fs.realpathSync(process.argv[2] || '.')
const tmp = fs.mkdtempSync(path.join(base, '.browser-test-'))
function invoke(mode, reject, baseDir = __dirname) {
  const result = spawnSync(process.execPath, [path.join(baseDir, 'verify.cjs'), mode, tmp],
    { encoding: 'utf8', timeout: 10000 })
  assert.equal(result.status, reject ? 1 : 0, result.stderr)
  if (reject) assert.match(result.stderr, reject)
}
function alter(name, change, reason) {
  const file = path.join(tmp, name), data = fs.readFileSync(file)
  if (change) fs.writeFileSync(file, change(data))
  else fs.renameSync(file, file + '.missing')
  invoke('check', reason)
  fs.writeFileSync(file, data)
  console.log('Rejected', change ? 'modified' : 'missing', name)
}
try {
  for (const name of Object.keys(require('./approved.json'))) {
    const target = path.join(tmp, name)
    fs.mkdirSync(path.dirname(target), { recursive: true })
    fs.copyFileSync(path.join(base, name), target)
  }
  fs.cpSync(path.join(base, 'browser-evidence'), path.join(tmp, 'browser-evidence'), { recursive: true })
  invoke('check')
  const append = data => Buffer.concat([data, Buffer.from('\n')])
  alter('08-night-shift/web/game.js', append, /Unreviewed input/)
  alter('06-tidekeepers/source-id.txt', append, /Unreviewed input/)
  alter('browser-evidence/04-sokoban-room-3.png', null, /ENOENT/)
  alter('browser-evidence/04-sokoban.json', append, /traceSha256/)
  const runner = path.join(tmp, 'runner')
  fs.mkdirSync(runner)
  for (const file of ['verify.cjs', 'scenarios.cjs', 'approved.json']) {
    fs.copyFileSync(path.join(__dirname, file), path.join(runner, file))
  }
  invoke('check', null, runner)
  const manifest = path.join(runner, 'approved.json')
  fs.writeFileSync(manifest, '{')
  invoke('run', /SyntaxError/, runner)
  fs.copyFileSync(path.join(__dirname, 'approved.json'), manifest)
  invoke('check', /incomplete/, runner)
  console.log('Rejected a stale result after a malformed manifest was restored')
  const receipt = 'browser-evidence/receipt.json'
  fs.copyFileSync(path.join(base, receipt), path.join(tmp, receipt))
  const game = path.join(tmp, '04-sokoban/web/index.html')
  fs.renameSync(game, game + '.missing')
  invoke('check', /ENOENT/)
  invoke('run', /ENOENT/) // preflight fails before Playwright loads
  fs.renameSync(game + '.missing', game)
  invoke('check', /incomplete/)
  console.log('Rejected missing entry and stale success after a failed run with the entry restored')
} finally { fs.rmSync(tmp, { recursive: true, force: true }) }
