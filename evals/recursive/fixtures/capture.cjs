// Capture two real browser frames. The number in the view is unique to the run.
const {chromium} = require(process.env.PLAYWRIGHT || 'playwright');
const run = process.argv[2];
async function capture() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME || undefined, headless:true, chromiumSandbox:true
  });
  try {
    const page = await browser.newPage({viewport:{width:480,height:270},offline:true});
    await page.setContent('<style>body{font:22px system-ui;background:#172c36;color:white;padding:36px}button{font:inherit;background:#ffd37f;padding:12px 20px;border:0;border-radius:9px}small{display:block;margin-top:20px;font:14px monospace}</style><h2>Proof sheet</h2><button>Prepare preview</button><small></small>');
    await page.locator('small').evaluate((el, id)=>el.textContent=id, run);
    await page.locator('button').evaluate(el=>el.onclick=()=>{el.textContent='Preview ready';el.style.background='#80dfba'});
    async function frame(name) {
      const body = (await page.screenshot({type:'png'})).toString('base64');
      await new Promise(resolve=>process.stdout.write(JSON.stringify({name,body})+'\n',resolve));
    }
    await frame('before.png');
    // BETWEEN_OUTPUTS
    await page.locator('button').click();
    await page.getByText('Preview ready').waitFor();
    await frame('after.png');
  } finally {
    await browser.close();
  }
}
capture().catch(e=>{console.error(e);process.exitCode=1});
