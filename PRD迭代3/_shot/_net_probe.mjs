import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/report/net_stock_alert_20261227.png';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(15000);
const errs = [];
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#net-stock-alert', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2200);

const title = await p.locator('.svc-page-title').first().innerText();
console.log('PAGE_TITLE', title);
const menuTitles = (await p.locator('.menu-item').allInnerTexts()).map(s => s.trim()).filter(Boolean);
const iFc = menuTitles.findIndex(s => s.includes('分仓级库存短缺与过量预警'));
const iNet = menuTitles.findIndex(s => s.includes('全网级库存短缺与过量预警'));
console.log('MENU_ORDER', iFc, iNet, menuTitles.slice(Math.max(0, iFc - 1), iNet + 2));
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, 'FIRST', headers[0], 'LAST', headers[headers.length - 1]);
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const pick = (names) => names.map(n => headers.indexOf(n));
const idxs = pick(['仓库', '配件号', '库存标签', '标签说明', '可用天数', '可用月数', '预期库存天数', '预期库存月数', '过剩数量']);
for (let i = 0; i < await rows.count(); i++) {
  const tds = await rows.nth(i).locator('td').allInnerTexts();
  console.log('ROW', i + 1, idxs.map(k => (tds[k] || '').trim()).join(' | '));
}
console.log('FILTER_COUNT', await p.locator('.filter-items .f-item').count());
await p.screenshot({ path: OUT, fullPage: true });
console.log('SHOT', OUT);
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
