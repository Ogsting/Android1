// 用本机 Chrome 手机视口驱动 uni-app H5 端，真实点击/输入后截图
// 关键：uni-app 的 H5 组件是自定义标签，el.click() 会点到外层容器，
//       必须按元素中心坐标用真实鼠标事件点击。
import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'
import puppeteer from 'puppeteer-core'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const OUT = path.resolve(__dirname, '..', '..', 'screenshots')
fs.mkdirSync(OUT, { recursive: true })

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const BASE = 'http://localhost:5173'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--no-sandbox', '--disable-gpu', '--hide-scrollbars'],
  defaultViewport: { width: 390, height: 844, deviceScaleFactor: 2 }
})
const page = await browser.newPage()
const logs = []
page.on('console', (m) => {
  const t = m.text()
  if (m.type() === 'error' || t.startsWith('[')) {
    console.log('[console]', m.type(), t.slice(0, 140))
    logs.push(`${m.type()}: ${t}`)
  }
})

async function shot(name) {
  const p = path.join(OUT, name)
  await page.screenshot({ path: p })
  console.log('shot:', name, fs.statSync(p).size)
}

/** 按元素中心用真实鼠标点击；selector 为 CSS 选择器，text 为可选的文本匹配 */
async function click(selector, text) {
  const pos = await page.evaluate((sel, txt) => {
    let els = Array.from(document.querySelectorAll(sel))
    if (txt) els = els.filter((e) => ((e.innerText || e.textContent || '').trim()).includes(txt))
    if (!els.length) return null
    // 取最内层那个（避免点到外层容器）
    const el = els[els.length - 1]
    el.scrollIntoView({ block: 'center' })
    const r = el.getBoundingClientRect()
    return { x: r.x + r.width / 2, y: r.y + r.height / 2 }
  }, selector, text || '')
  if (!pos) { console.log('click NOTFOUND:', selector, text); return false }
  await page.mouse.click(pos.x, pos.y)
  await sleep(900)
  return true
}

async function goto(url) {
  await page.goto(BASE + url, { waitUntil: 'networkidle2', timeout: 30000 })
  await sleep(1200)
}

async function typeSearch(value) {
  const input = await page.$('uni-input input')
  if (!input) return
  const box = await input.boundingBox()
  await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2)
  await sleep(150)
  // 先全选删除，再输入
  await page.keyboard.down('Control'); await page.keyboard.press('KeyA'); await page.keyboard.up('Control')
  await page.keyboard.press('Backspace')
  if (value) await page.keyboard.type(value)
  await sleep(300)
}

try {
  // 1. 首页列表（5 条）—— 三段式布局
  await goto('/')
  await page.waitForSelector('.item', { timeout: 20000 })
  await sleep(500)
  await shot('01_index_list.png')

  // 2. 搜索「张」→ 1 条，并写入搜索历史
  await typeSearch('张')
  await click('uni-button.btn-search')
  await sleep(900)
  await shot('02_index_search.png')

  // 3. 点「加载更多」把剩余数据拉完（共 7 条）
  await typeSearch('')
  await click('uni-button.btn-search')
  await sleep(900)
  await click('uni-button', '加载更多')
  await sleep(1200)
  await shot('03_index_more.png')

  // 4. 详情页
  await click('.item')
  await sleep(1200)
  await shot('04_detail.png')

  // 5. 收藏
  await click('uni-button', '收藏')
  await sleep(600)
  await shot('05_detail_favorite.png')

  // 6. 返回 → 切到「收藏」tab
  await click('uni-button', '返回')
  await sleep(1000)
  await click('.uni-tabbar__item', '收藏')
  await sleep(1000)
  await shot('06_favorite.png')

  // 7. 「我的」tab：显示登录状态与搜索历史
  await click('.uni-tabbar__item', '我的')
  await sleep(1000)
  await shot('07_mine.png')

  // 8. 登录（写入 localStorage）
  await click('uni-button', '登录')
  await sleep(700)
  await shot('08_mine_login.png')

  // 9. EventChannel 跳详情
  await click('uni-button', 'EventChannel')
  await sleep(1200)
  await shot('09_eventchannel_detail.png')
} catch (e) {
  console.log('SCRIPT ERROR:', e.message)
} finally {
  fs.writeFileSync(path.join(OUT, 'console_log.txt'), logs.join('\n'), 'utf8')
  console.log('console log saved:', logs.length, 'lines')
  await browser.close()
}
