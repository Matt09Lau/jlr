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
for (const kw of ['过去1年加权月均销量','过去3个月月均销量','过去6个月月均销量','过去12个月月均销量','呆滞数量','过剩数量','是否过剩','未来第12周预测']) {
  console.log('HAS', kw, headers.includes(kw), 'idx', headers.indexOf(kw));
}
console.log('NO 到货', !headers.some(h => h.includes('到货')), 'NO 库存周', !headers.some(h => h.includes('周库存')));
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const row0 = (await rows.nth(0).locator('td').allInnerTexts()).map(s => s.trim());
console.log('ROW0 fields', JSON.stringify({
  avg3: row0[headers.indexOf('过去3个月月均销量')],
  weighted: row0[headers.indexOf('过去1年加权月均销量')],
  months: row0[headers.indexOf('预期库存月数')],
  dullQty: row0[headers.indexOf('呆滞数量')],
  excessQty: row0[headers.indexOf('过剩数量')],
  w12: row0[headers.indexOf('未来第12周预测')]
}));
await p.screenshot({ path: OUT + 'stock_alert_review_20261222.png', fullPage: true });

// 筛选项测试（是否过剩 = 是）
try {
  const item = p.locator('.filter-items .f-item', { hasText: '是否过剩' });
  console.log('EXCESS_ITEM', await item.count());
  await item.locator('.ant-select').click({ force: true });
  await p.waitForTimeout(350);
  await p.locator('.ant-select-item-option', { hasText: /^是$/ }).first().click({ force: true });
  await p.locator('.filter-actions .ant-btn').first().click({ force: true });
  await p.waitForTimeout(500);
  console.log('FILTERED_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
  await p.locator('.filter-actions .ant-btn').nth(1).click({ force: true });
  await p.waitForTimeout(400);
  console.log('RESET_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
} catch (e) { console.log('FILTER_ERR', e.message.slice(0, 200)); }
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
