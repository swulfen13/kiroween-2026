// Galeriebilder für Devpost (3:2, 1800x1200) aus der echten Oberfläche mit echten Laufdaten.
import { chromium } from 'playwright'
import { mkdirSync } from 'node:fs'
const BASE = 'http://localhost:5190', OUT = '../../docs/gallery'; mkdirSync(OUT, { recursive: true })
const b = await chromium.launch()
const ctx = await b.newContext({ viewport: { width: 1350, height: 900 }, deviceScaleFactor: 4 / 3, colorScheme: 'dark' })
const p = await ctx.newPage()
const sleep = ms => new Promise(r => setTimeout(r, ms))
const shot = async name => { await sleep(900); await p.screenshot({ path: `${OUT}/${name}.jpg`, type: 'jpeg', quality: 90 }); console.log(name) }
await p.goto(BASE + '/title.html'); await shot('01-title')
await p.goto(BASE); await sleep(1500); await shot('02-graveyard')
await p.locator('text=deprecatedcode-oauth2lib').first().click(); await sleep(1500); await shot('03-oauth2lib-vitality')
await p.goto(BASE + '/code.html?f=guard'); await shot('04-guard')
await p.goto(BASE); await sleep(800); await p.locator('text=breily-juno').first().click(); await sleep(1200)
await p.locator('text=What happened in the night').first().evaluate(e => e.scrollIntoView({ block: 'start' })); await p.mouse.wheel(0, -40); await shot('05-juno-guard-rejects')
await p.goto(BASE + '/code.html?f=gitlog-deprecatedcode-oauth2lib'); await shot('06-git-log')
await b.close()
