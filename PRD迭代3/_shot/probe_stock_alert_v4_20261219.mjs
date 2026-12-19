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

console.log('KPI_BLOCKS', await p.locator('.sa-kpis').count(), 'KPI_CARDS', await p.locator('.sa-kpi').count());
const labels = await p.locator('.filter-items .f-label').allInnerTexts();
console.log('FILTER_ITEMS', labels.length, JSON.stringify(labels.map(s => s.replace(/\s+/g,''))));
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, 'FIRST_3', headers.slice(0, 3).join(','));
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
console.log('ROW_CLASS_CRITICAL', await p.locator('tr.rpt-row-critical').count());
console.log('TD_BG', await rows.nth(0).locator('td').first().evaluate(el => getComputedStyle(el).backgroundColor));
console.log('COLOR_HIGH', await p.locator('.sa-warn-high').count(), 'COLOR_LOW', await p.locator('.sa-warn-low').count(), 'TAG_DULL', await p.locator('.sa-tag-dull').count(), 'TAG_PART', await p.locator('.sa-tag-part').count());

await p.screenshot({ path: OUT + 'stock_alert_v4_20261219.png', fullPage: true });

// 筛选测试：预期库存预警 = 高库存预警（去掉数据日期后索引 7）
try {
  const sels = p.locator('.filter-items .ant-select');
  await sels.nth(7).click({ force: true });
  await p.waitForTimeout(350);
  await p.locator('.ant-select-item-option', { hasText: '高库存预警' }).first().click({ force: true });
  await p.waitForTimeout(300);
  await p.locator('.filter-actions .ant-btn').first().click({ force: true });
  await p.waitForTimeout(500);
  console.log('FILTERED_ROWS_HIGH', await p.locator('.ant-table-tbody tr.ant-table-row').count());
  await p.locator('.filter-actions .ant-btn').nth(1).click({ force: true });
  await p.waitForTimeout(400);
  console.log('RESET_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
} catch (e) { console.log('FILTER_TEST_ERR', e.message.slice(0, 200)); }
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
