// Trusted replay plans. Each tuple gives keys, an expected subset of the
// live page state, and optionally a name for a fresh viewport screenshot.
// UDLR = arrows, + = Enter, . = Space. Lowercase letters are literal keys.
const arrows = { U: 'ArrowUp', D: 'ArrowDown', L: 'ArrowLeft', R: 'ArrowRight' }
const key = c => ({ ...arrows, '+': 'Enter', '.': 'Space' })[c] || c

function* moonfreight() {
  const start = { room: 1, player: 24, boxes: [17], moves: 0, won: false }
  yield ['', start, 'start']
  yield ['U', { player: 17, boxes: [10], moves: 1 }, 'push']
  yield ['U', { player: 17, boxes: [10], moves: 1, feedback: 'blocked' }]
  yield ['z', start]
  yield ['z', { ...start, feedback: 'empty' }]
  yield ['UD', { player: 24, boxes: [10], moves: 2 }]
  yield ['r', start]
  const layouts = [[24, [17]], [35, [27, 28]], [56, [39, 40, 41]]]
  const targets = [[12], [11, 12], [21, 23, 60]]
  for (const [i, solution] of ['ULURR', 'RUUDLDLUULUR', 'RRRUUDDLLUUUDRRURDD'].entries()) {
    const [player, boxes] = layouts[i]
    const reset = { room: i + 1, player, boxes, moves: 0, won: false }
    const solved = { room: i + 1, moves: solution.length, won: true, boxes: targets[i] }
    if (i === 1) yield ['LUR', { feedback: 'blocked', boxes, moves: 2 }]
    yield ['rz', reset]
    yield [solution, solved, 'room-' + (i + 1)]
    yield ['L', solved]
    yield ['z', { moves: solution.length - 1, won: false }]
    yield [solution.at(-1), solved]
    yield ['rz', reset]
    yield [solution, solved]
    yield ['+z', { room: (i + 1) % 3 + 1, moves: 0, won: false, feedback: 'empty' }]
  }
  yield ['r', start]
}

function* tides() {
  yield ['', { island: 1, turn: 0, stock: 7, energy: 12 }, 'start']
  yield ['.', { turn: 1, B5: 4 }, 'step']
  yield ['r', { turn: 0, B5: 0 }]
  yield ['2b+', { stock: 3, message: 'Need more timber', build: '' }]
  yield ['p+', { stock: 0, build: 'pump' }]
  yield ['x+', { stock: 3, build: '' }]
  for (const island of [1, 2, 3]) for (const defended of [false, true]) {
    const energy = [12, 16, 20][island - 1]
    const losses = defended ? [island === 3 ? 11 : 0, 0, 0]
      : [[12, 11, 0], [15, 14, 0], [11, 17, 0]][island - 1]
    const finish = defended ? 60 : Math.max(...losses)
    yield [String(island), { island, turn: 0, energy, lost: [0, 0, 0], end: '' }]
    for (let t = 0; t < finish; t++) {
      if (defended && island === 1 && !t) yield ['b+', { build: 'wall', stock: 3 }]
      if (defended && island === 2 && (t >= 6 && t <= 19 || t >= 40 && t <= 55))
        yield [t % 2 ? 'x+' : 'p+', { build: t % 2 ? '' : 'pump', stock: t % 2 ? 3 : 0 }]
      if (defended && island === 3 && t === 12) yield ['b+', { build: 'wall', stock: 4 }]
      if (defended && island === 3 && t === 20) yield ['RRRRRRUUU+', { build: 'wall', stock: 0 }]
      const turn = t + 1
      const expected = { turn, lost: losses.map(k => k <= turn ? k : 0), end: '' }
      if (island === 1 && turn === 4) expected.D4 = defended ? 4 : 0
      if (island === 2 && turn === 7 && defended) Object.assign(expected, { pumped: 8, energy: 15 })
      if (island === 3 && !defended && [6, 12, 14, 16].includes(turn))
        expected.fork = ({ 6: [3, 1], 12: [2, 2], 14: [1, 3], 16: [0, 4] })[turn]
      if (turn === finish) {
        expected.end = defended ? 'Harbor safe' : 'Evacuated'
        expected.energy = island === 2 && defended ? 1 : energy
        yield ['.', expected, 'island-' + island + (defended ? '-defended' : '-idle')]
      } else yield ['.', expected]
    }
  }
}

function* night() {
  const start = { t: 0, x: 10, y: 12, A: true, B: true, file: false, pass: false,
    key: false, heat: 0, alerts: 0, end: '', overlay: '' }
  yield ['', start, 'start']
  yield ['w', { x: 10, y: 11, t: 1 }, 'step']
  yield ['ww', { t: 3, y: 10, note: 'Maglock linked to B. Ivo watches beyond.' }]
  yield ['nn', start]
  const west = 'aaaaaaaawwwwssddddd'
  const east = 'ddddddddwwwwssaaaaa'
  const extracted = { x: 10, y: 12, file: true, alerts: 0, end: 'Extracted', B: true }
  for (const route of ['stealth', 'blackout', 'camera', 'guard', 'timeout']) {
    if (route === 'blackout' || route === 'camera') {
      yield [east, { t: 19, key: true, x: 13, y: 10 }]
      const on = route === 'camera'
      yield [on ? '.' : 'e', { t: 20, A: on }]
      yield ['www', { t: 23, heat: on ? 1 : 0 }]
      yield ['w', { t: 24, heat: on ? 2 : 0 }]
      yield ['w', { t: 25, x: 13, y: 5, A: on, heat: on ? 3 : 0,
        end: on ? 'Captured' : '' }, on ? route : 'cameras-off']
      if (on) yield ['l', { overlay: 'l', note: 'Captured by Cam A2. Leave red tiles now!' }, 'camera-log']
      else {
        yield ['wwwaaae', { t: 32, file: true, A: false }]
        yield ['dddssssssssssaaa', { ...extracted, A: false, t: 48 }, route]
      }
    } else {
      yield [west + 'w', { t: 20, pass: true, x: 7, y: 9 }]
      if (route === 'guard') {
        yield ['wwwwwwdddssss', { t: 33, end: 'Captured', heat: 3,
          note: 'Captured by Ivo. Leave red tiles now!' }, route]
      } else {
        yield ['wwwwwwwddde', { t: 31, file: true, A: true }]
        if (route === 'stealth') yield ['aaassssssssssddd', { ...extracted, A: true, t: 47 }, route]
        else yield ['.'.repeat(29), { t: 60, file: true, end: 'Ferry departed' }, route]
      }
    }
    yield ['n', start]
  }
}

module.exports = { key, games: [
  {
    id: '04-sokoban', scripts: ['game.js', 'scene.js', 'browser.js'], extra: ['terminal.js'],
    plan: moonfreight, read: () => ({ room: depot.level + 1, player: depot.state.player,
      boxes: [...depot.state.boxes].sort((a, b) => a - b), moves: depot.history.length, won: depot.won, feedback })
  },
  {
    id: '06-tidekeepers', scripts: ['tide.js', 'art.js', 'view.js'], extra: ['capture.js', 'beacon.png'],
    plan: tides, read: () => ({
      island: game.n + 1, turn: game.turn, energy: game.energy, stock: game.stock, end: game.end,
      lost: game.sites.map(s => s.lost), message, build: game.t[focus].build, pumped: game.t[57].drain,
      B5: game.t[53].water, D4: game.t[42].water, F6Height: game.t[70].h,
      fork: [58, 70].map(i => game.t[57].flow.find(([j]) => i === j)?.[1] || 0)
    })
  },
  {
    id: '08-night-shift', scripts: ['game.js', 'view.js', 'input.js'], extra: [],
    plan: night, read: () => ({ ...game, overlay: page })
  }
] }
