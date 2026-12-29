import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/report/replace_chain_20261229_v2.png';
const OUT_DROP = 'D:/数策/捷豹路虎项目/PRD迭代3/report/replace_chain_filter_20261229_v2.png';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(20000);
const errs = [];
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#replace', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2200);

const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, headers.join('|'));
const expect = '配件号|最新配件号|物料替代链|最新可采购件|人工调整可采购件|替代时间|替代是否超过一年|更新时间|操作';
console.log('ORDER_OK', headers.join('|') === expect);
const iDate = headers.indexOf('替代时间');
const iOver = headers.indexOf('替代是否超过一年');
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
const base = new Date(2026, 10, 17);
let bad = 0;
for (let i = 0; i < await rows.count(); i++) {
  const tds = await rows.nth(i).locator('td').allInnerTexts();
  const ds = (tds[iDate] || '').trim(), flag = (tds[iOver] || '').trim();
  const [y, m, d] = ds.split('-').map(Number);
  if (((base - new Date(y, m - 1, d)) > 365 * 86400000 ? '是' : '否') !== flag) { bad++; console.log('MISMATCH', i + 1, ds, flag); }
}
console.log('LOGIC_CHECK bad=' + bad);
const filters = p.locator('.filter-items .f-item');
console.log('FILTER_COUNT', await filters.count());
await p.screenshot({ path: OUT, fullPage: true });
console.log('SHOT', OUT);

await filters.nth(2).locator('.ant-select').click();
await p.waitForTimeout(300);
console.log('OPTIONS', (await p.locator('.ant-select-dropdown:visible .ant-select-item-option').allInnerTexts()).join('|'));
await p.screenshot({ path: OUT_DROP, fullPage: false });
console.log('SHOT_DROP', OUT_DROP);

await p.locator('.ant-select-dropdown:visible .ant-select-item-option').filter({ hasText: '是' }).first().click();
await p.waitForTimeout(200);
await p.locator('.filter-actions .ant-btn-primary').click();
await p.waitForTimeout(400);
console.log('FILTER_是 msg=' + (await p.locator('.ant-message').allInnerTexts()).join('|'));
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
