import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/report/replace_chain_20261229.png';
const OUT_DROP = 'D:/数策/捷豹路虎项目/PRD迭代3/report/replace_chain_filter_20261229.png';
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

console.log('PAGE_TITLE', (await p.locator('.breadcrumb, .ant-breadcrumb, .page-title').allInnerTexts()).join(' | '));
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, headers.join('|'));
const iDate = headers.indexOf('替代时间');
const iOver = headers.indexOf('替代是否超过一年');
console.log('IDX', iDate, iOver);
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const base = new Date(2026, 10, 17);
let bad = 0, yes = 0, no = 0;
for (let i = 0; i < await rows.count(); i++) {
  const tds = await rows.nth(i).locator('td').allInnerTexts();
  const ds = (tds[iDate] || '').trim(), flag = (tds[iOver] || '').trim();
  const [y, m, d] = ds.split('-').map(Number);
  const ann = new Date(y, m - 1, d); ann.setFullYear(y + 1);
  const expect = ann < base ? '是' : '否';
  if (expect !== flag) { bad++; console.log('MISMATCH', i + 1, ds, flag, expect); }
  if (flag === '是') yes++; else no++;
}
console.log('LOGIC_CHECK bad=' + bad + ' 是=' + yes + ' 否=' + no);
const filters = p.locator('.filter-items .f-item');
console.log('FILTER_COUNT', await filters.count());
console.log('FILTER_LABELS', (await filters.allInnerTexts()).map(s => s.trim()).join('|'));
await p.screenshot({ path: OUT, fullPage: true });
console.log('SHOT', OUT);

// 打开「替代是否超过一年」下拉截图
await filters.nth(2).locator('.ant-select').click();
await p.waitForTimeout(300);
const opts = await p.locator('.ant-select-dropdown:visible .ant-select-item-option').allInnerTexts();
console.log('OPTIONS', opts.join('|'));
await p.screenshot({ path: OUT_DROP, fullPage: false });
console.log('SHOT_DROP', OUT_DROP);

// 筛选「是」并校验
await p.locator('.ant-select-dropdown:visible .ant-select-item-option').filter({ hasText: '是' }).first().click();
await p.waitForTimeout(200);
await p.locator('.filter-actions .ant-btn-primary').click();
await p.waitForTimeout(400);
const after = p.locator('.ant-table-tbody tr.ant-table-row');
let bad2 = 0;
for (let i = 0; i < await after.count(); i++) {
  const tds = await after.nth(i).locator('td').allInnerTexts();
  if ((tds[iOver] || '').trim() !== '是') bad2++;
}
console.log('FILTER_是 msg=' + (await p.locator('.ant-message').allInnerTexts()).join('|') + ' rows=' + await after.count() + ' bad=' + bad2);
await p.locator('.ant-pagination-item-2').click();
await p.waitForTimeout(300);
const after2 = p.locator('.ant-table-tbody tr.ant-table-row');
let bad3 = 0;
for (let i = 0; i < await after2.count(); i++) {
  const tds = await after2.nth(i).locator('td').allInnerTexts();
  if ((tds[iOver] || '').trim() !== '是') bad3++;
}
console.log('FILTER_是 page2 rows=' + await after2.count() + ' bad=' + bad3);
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
