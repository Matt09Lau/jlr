import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 2 });
p.setDefaultTimeout(20000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#po-atb', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
const DEMO = 'JX9A5K019AB';
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
const n = await rows.count();
let idx = 0;
for (let i = 0; i < n; i++) {
  if ((await rows.nth(i).innerText()).replace(/\s+/g, '').includes(DEMO)) { idx = i; break; }
}
console.log('ATB_ROW', idx, (await rows.nth(idx).innerText()).replace(/\s+/g, ' ').slice(0, 240));
let heads = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('HAS_MPQ_COL', heads.some(h => h === 'MPQ'), 'HEADS_TAIL', heads.slice(-12).join(','));
await p.evaluate(() => { document.querySelectorAll('.ant-table-content, .ant-table-body').forEach(el => { el.scrollLeft = 350; }); });
await p.waitForTimeout(400);
await p.screenshot({ path: OUT + 'mpqfree_atb_list_20261218.png' });

// 计算详情
await rows.nth(idx).locator('span.link-btn', { hasText: '详情' }).first().click();
await p.waitForTimeout(900);
const modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
const txt = (await modal.innerText()).replace(/\s+/g, ' ');
console.log('DETAIL', txt.slice(0, 420));
console.log('HAS_MPQ_FIELD', txt.includes('MPQ'));
await modal.screenshot({ path: OUT + 'mpqfree_atb_detail_20261218.png' });
await b.close();
console.log('SHOTS_DONE');
