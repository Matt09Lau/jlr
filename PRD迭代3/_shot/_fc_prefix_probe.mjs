import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/report/stock_alert_fc_prefix_20261224.png';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(12000);
const errs = [];
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#stock-alert', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2000);

console.log('PAGE_TITLE', await p.locator('.svc-page-title').first().innerText());
console.log('MENU_TITLE', await p.locator('.menu-item', { hasText: '分仓级库存短缺与过量预警' }).count());
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length);
const tagIdx = headers.indexOf('库存标签');
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const tagVals = [];
for (let i = 0; i < await rows.count(); i++) {
  const tds = await rows.nth(i).locator('td').allInnerTexts();
  tagVals.push(tds[tagIdx].trim());
}
console.log('TAG_VALUES', JSON.stringify([...new Set(tagVals)]));

await p.screenshot({ path: OUT, fullPage: true });
console.log('SHOT', OUT);

// 库存标签筛选下拉枚举值
try {
  const item = p.locator('.filter-items .f-item', { hasText: '库存标签' }).filter({ has: p.locator('.ant-select') }).first();
  await item.locator('.ant-select').click({ force: true });
  await p.waitForTimeout(350);
  const opts = (await p.locator('.ant-select-item-option').allInnerTexts()).map(s => s.trim());
  console.log('TAG_OPTIONS', JSON.stringify(opts));
  await p.keyboard.press('Escape');
  await p.waitForTimeout(200);
} catch (e) { console.log('OPT_ERR', e.message.slice(0, 200)); }

console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
