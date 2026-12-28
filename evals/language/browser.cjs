// Run only the local, reviewed six-frame probe. No network or server is needed.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {chromium} = require(process.env.PLAYWRIGHT_DIR || 'playwright')

async function check(moduleFile, referenceFile) {
  const expected = fs.readFileSync(referenceFile)
  assert.equal(expected.length, 49152)
  const bytes = fs.readFileSync(moduleFile)
  const browser = await chromium.launch({chromiumSandbox: true, executablePath: process.env.CHROMIUM_PATH})
  try {
    const page = await browser.newPage({offline: true})
    await page.setContent('<canvas width="64" height="32"></canvas>')
    const pixels = await page.evaluate(async data => {
      const {module, instance} = await WebAssembly.instantiate(Uint8Array.from(data))
      if (WebAssembly.Module.imports(module).length) throw Error('Unexpected Wasm import')
      const {memory, frame, draw} = instance.exports
      const ctx = document.querySelector('canvas').getContext('2d', {willReadFrequently: true})
      const frames = []
      for (const step of [0, 1, 9, 63, 64, 255]) {
        draw(step)
        const rgba = new Uint8ClampedArray(memory.buffer, frame(), 64 * 32 * 4)
        ctx.putImageData(new ImageData(rgba, 64, 32), 0, 0)
        frames.push(...ctx.getImageData(0, 0, 64, 32).data)
      }
      return frames
    }, [...bytes])
    assert(Buffer.from(pixels).equals(expected), 'Unexpected pixels in browser output')
    console.log('PASS', browser.version(), bytes.length, 'Wasm bytes, six matching frames')
  } finally {
    await browser.close()
  }
}
check(...process.argv.slice(2)).catch(error => {
  console.error(error.message)
  process.exitCode = 1
})
