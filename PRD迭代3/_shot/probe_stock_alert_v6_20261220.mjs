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
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, 'NAME_COL', headers[3], 'FC_COL', headers[18]);
console.log('FIRST_FC_VALUE', (await p.locator('.ant-table-tbody tr.ant-table-row').nth(0).locator('td').nth(18).innerText()).trim());
console.log('ROW_COUNT', await p.locator('.ant-table-tbody tr.ant-table-row').count());
console.log('KPI_BLOCKS', await p.locator('.sa-kpis').count(), 'TD_BG', await p.locator('.ant-table-tbody tr.ant-table-row').nth(0).locator('td').first().evaluate(el => getComputedStyle(el).backgroundColor));

await p.screenshot({ path: OUT + 'stock_alert_v6_20261220.png', fullPage: true });

// 筛选测试：是否呆滞 = 是（下拉顺序：销售组织~库存标签~是否呆滞 = index 11）
try {
  const sels = p.locator('.filter-items .ant-select');
  console.log('SELECT_COUNT', await sels.count());
  await sels.nth(11).click({ force: true });
  await p.waitForTimeout(350);
  await p.locator('.ant-select-item-option', { hasText: '是' }).first().click({ force: true });
  await p.waitForTimeout(300);
  await p.locator('.filter-actions .ant-btn').first().click({ force: true });
  await p.waitForTimeout(500);
  console.log('FILTERED_ROWS_DULL', await p.locator('.ant-table-tbody tr.ant-table-row').count());
  await p.locator('.filter-actions .ant-btn').nth(1).click({ force: true });
  await p.waitForTimeout(400);
  console.log('RESET_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
} catch (e) { console.log('FILTER_TEST_ERR', e.message.slice(0, 200)); }
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
