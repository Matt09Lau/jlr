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
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length);
console.log('FIRST_5', headers.slice(0, 5).join(','));
console.log('LAST_4', headers.slice(-4).join(','));
console.log('FILTER_ITEMS', await p.locator('.filter-items .f-item').count());
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
console.log('TABLE_TITLE_BAR', await p.locator('section.card').last().locator('div').first().evaluate(el => ({ text: (el.innerText || '').replace(/\s+/g, ' ').slice(0, 80), cls: el.className, mb: getComputedStyle(el).marginBottom })).catch(e => ({ err: e.message })));
console.log('ROW_CLASS_CRITICAL', await p.locator('tr.rpt-row-critical').count());
const bg = await rows.nth(0).locator('td').first().evaluate(el => getComputedStyle(el).backgroundColor);
const bg2 = await rows.nth(1).locator('td').first().evaluate(el => getComputedStyle(el).backgroundColor);
console.log('TD_BG', bg, bg2);
console.log('COLOR_HIGH', await p.locator('.sa-warn-high').count(), 'COLOR_LOW', await p.locator('.sa-warn-low').count(), 'TAG_DULL', await p.locator('.sa-tag-dull').count(), 'TAG_PART', await p.locator('.sa-tag-part').count());
const first = (await rows.nth(0).locator('td').allInnerTexts()).map(s => s.replace(/\s+/g, '').slice(0, 16));
console.log('FIRST_ROW_12', first.slice(0, 12).join('|'));

await p.screenshot({ path: OUT + 'stock_alert_v3_20261219.png', fullPage: true });

// 筛选测试：预期库存预警 = 高库存预警
try {
  const sels = p.locator('.filter-items .ant-select');
  await sels.nth(8).click({ force: true });
  await p.waitForTimeout(350);
  const opt = p.locator('.ant-select-item-option', { hasText: '高库存预警' }).first();
  await opt.click({ force: true });
  await p.waitForTimeout(350);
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
