import path from 'path'
import fs from 'fs'
import { fileURLToPath } from 'url'
import puppeteer from 'puppeteer-core'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const OUT = path.resolve(__dirname, '..', '..', 'screenshots')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const browser = await puppeteer.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless: 'new',
  args: ['--no-sandbox', '--disable-gpu', '--hide-scrollbars'],
  defaultViewport: { width: 390, height: 844, deviceScaleFactor: 2 }
})
const page = await browser.newPage()
await page.goto('http://localhost:5173/', { waitUntil: 'domcontentloaded' })
await sleep(4000)
const p = path.join(OUT, '10_error_state.png')
await page.screenshot({ path: p })
console.log('shot:', p, fs.statSync(p).size)
const txt = await page.evaluate(() => document.body.innerText.replace(/\n+/g, ' | '))
console.log('界面文字:', txt.slice(0, 200))
await browser.close()
