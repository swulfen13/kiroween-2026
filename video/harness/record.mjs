// Nimmt die Demo-Szenen aus der ECHTEN Dashboard-Komponente auf (Daten = exportierte echte Läufe).
// Aufruf (im Ordner video/harness, Dev-Server läuft auf 5190): node record.mjs [szene ...]
import { chromium } from 'playwright'
import { mkdirSync, renameSync, existsSync, rmSync, readdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const BASE = 'http://localhost:5190'
const WANT = process.argv.slice(2)
const OUT = join(process.cwd(), '..', 'clips'); mkdirSync(OUT, { recursive: true })
const sleep = ms => new Promise(r => setTimeout(r, ms))
const CURSOR_JS = `addEventListener('DOMContentLoaded',()=>{const c=document.createElement('div');c.style.cssText='position:fixed;left:-50px;top:-50px;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:rgba(167,139,250,.55);border:2px solid #ede9fe;pointer-events:none;z-index:99999;transition:transform .15s';document.body.appendChild(c);addEventListener('mousemove',e=>{c.style.left=e.clientX+'px';c.style.top=e.clientY+'px'},true);addEventListener('mousedown',()=>c.style.transform='scale(1.8)',true);addEventListener('mouseup',()=>c.style.transform='scale(1)',true)})`

async function glide(page, sel) {
  const b = await page.locator(sel).first().boundingBox()
  await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2, { steps: 30 })
  await sleep(250)
}
async function scroll(page, dy, ms) { const n = Math.max(1, Math.round(ms / 40)); for (let i = 0; i < n; i++) { await page.mouse.wheel(0, dy / n); await sleep(40) } }

async function scene(name, fn) {
  if (WANT.length && !WANT.includes(name)) return
  const dir = join(OUT, '_tmp_' + name); if (existsSync(dir)) rmSync(dir, { recursive: true })
  const browser = await chromium.launch()
  const ctx = await browser.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, recordVideo: { dir, size: { width: 1920, height: 1080 } }, colorScheme: 'dark', reducedMotion: 'no-preference' })
  await ctx.addInitScript(CURSOR_JS)
  // Dashboard-Seiten größer zeichnen (wie 1440er Fenster auf 1080p); Titel/Code sind schon für 1920 gebaut.
  await ctx.addInitScript(`addEventListener('DOMContentLoaded',()=>{if(!/title|code/.test(location.pathname))document.getElementById('root').style.zoom='1.3333'})`)
  const page = await ctx.newPage()
  const t0 = Date.now(); console.log('▶', name)
  try { await fn(page) } catch (e) { console.error('  ✗', name, e.message) }
  const dur = (Date.now() - t0) / 1000
  await ctx.close(); await browser.close()
  const f = readdirSync(dir).find(x => x.endsWith('.webm'))
  renameSync(join(dir, f), join(OUT, name + '.webm')); rmSync(dir, { recursive: true })
  writeFileSync(join(OUT, name + '.json'), JSON.stringify({ duration: dur }))
  console.log('  ✓', name, dur.toFixed(1) + 's')
}

const slugs = (process.env.PG_SLUGS || '').split(',').filter(Boolean)
const hero = process.env.PG_HERO || slugs[0]

await scene('graveyard', async p => {
  await p.goto(BASE); await sleep(3500)
  await glide(p, `text=${hero}`); await sleep(1200)
  await p.mouse.down(); await p.mouse.up(); await p.locator(`text=${hero}`).first().click()
  await sleep(3500); await scroll(p, 700, 3000); await sleep(3500)
})
await scene('summon', async p => {
  await p.goto(BASE); await sleep(1500)
  await glide(p, 'input'); await p.locator('input').click()
  await p.keyboard.type('https://github.com/' + (process.env.PG_SUMMON || 'DeprecatedCode/oauth2lib'), { delay: 55 })
  await sleep(600); await glide(p, 'button:has-text("Summon")'); await p.locator('button:has-text("Summon")').click(); await sleep(3500)
})
for (const s of slugs) await scene('detail-' + s, async p => {
  await p.goto(BASE); await sleep(800); await p.locator(`text=${s}`).first().click(); await sleep(3000)
  await scroll(p, 600, 2500); await sleep(2500); await scroll(p, 900, 3500); await sleep(3000)
})
await scene('title', async p => { await p.goto(BASE + '/title.html'); await sleep(7000) })
await scene('outro', async p => { await p.goto(BASE + '/title.html?mood=proud&say=' + encodeURIComponent('Pick a tombstone. I left the lights on.') + '&s=' + encodeURIComponent(process.env.PG_OUTRO || 'Resurrecting the code we left behind.')); await sleep(7000) })
for (const f of (process.env.PG_CODE || '').split(',').filter(Boolean)) await scene('code-' + f, async p => { await p.goto(BASE + '/code.html?f=' + f); await sleep(6000) })
for (const s of slugs) await scene('timeline-' + s, async p => {
  await p.goto(BASE); await sleep(600); await p.locator(`text=${s}`).first().click(); await sleep(1200)
  await p.locator('text=What happened in the night').first().evaluate(e => e.scrollIntoView({ block: 'start' }))
  await p.mouse.wheel(0, -60); await sleep(2500)
  await glide(p, 'li:has-text("rejected")').catch(() => {}); await sleep(5000)
})
