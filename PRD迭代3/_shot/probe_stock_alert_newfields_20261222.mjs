import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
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

const labels = (await p.locator('.filter-items .f-label').allInnerTexts()).map(s => s.replace(/\s+/g,''));
console.log('FILTER_ITEMS', labels.length, JSON.stringify(labels));
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g,''));
console.log('COL_COUNT', headers.length);
const idxNew = headers.indexOf('36个月内新件');
const idxAtb = headers.indexOf('是否一次买断');
const idxW1 = headers.indexOf('未来第1周预测');
console.log('IDX_NEW', idxNew, 'IDX_ATB', idxAtb, 'IDX_W1', idxW1);
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const row0 = (await rows.nth(0).locator('td').allInnerTexts()).map(s => s.trim());
console.log('ROW0 new/atb', row0[idxNew], row0[idxAtb], '| around', row0[idxW1-2], row0[idxW1-1], row0[idxW1]);
await p.screenshot({ path: OUT + 'stock_alert_newfields_20261222.png', fullPage: true });

// 两新增筛选项测试
try {
  const sel = p.locator('.filter-items .ant-select').filter({ has: p.locator('span.f-label', { hasText: '36个月内新件' }) });
  // 用 label 文本定位其后的 select
  const newLabel = p.locator('.filter-items .f-item', { hasText: '36个月内新件' });
  console.log('NEW_LABEL_COUNT', await newLabel.count());
  const atbLabel = p.locator('.filter-items .f-item', { hasText: '是否一次买断' });
  console.log('ATB_LABEL_COUNT', await atbLabel.count());
  const selNew = newLabel.locator('.ant-select');
  await selNew.click({ force: true });
  await p.waitForTimeout(350);
  await p.locator('.ant-select-item-option', { hasText: '是' }).first().click({ force: true });
  await p.waitForTimeout(300);
  await p.locator('.filter-actions .ant-btn').first().click({ force: true });
  await p.waitForTimeout(500);
  console.log('FILTERED_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
  await p.locator('.filter-actions .ant-btn').nth(1).click({ force: true });
  await p.waitForTimeout(400);
  console.log('RESET_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
} catch (e) { console.log('FILTER_TEST_ERR', e.message.slice(0, 200)); }
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
