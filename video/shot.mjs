// Schneller Prüf-Screenshot: node shot.mjs <url> <out.jpg>
import { chromium } from 'playwright'
const [url, out] = process.argv.slice(2)
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } })
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type()==='error' && errs.push(m.text()))
await p.goto(url); await p.waitForTimeout(2500)
await p.screenshot({ path: out, type: 'jpeg', quality: 92 })
console.log('errors:', JSON.stringify(errs)); await b.close()
