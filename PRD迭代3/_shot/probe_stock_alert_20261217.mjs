import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(10000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
p.on('console', m => { if(m.type()==='error'||m.type()==='warning') console.log('CONSOLE_'+m.type()+':', m.text().slice(0,300)); });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#stock-alert', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);
console.log('BODY_TEXT', (await p.locator('body').innerText()).slice(0,800));

console.log('TITLE_COUNT', await p.getByText('库存短缺与过量预警', { exact: true }).count());
console.log('KPIS', JSON.stringify(await p.locator('.sa-kpi').allInnerTexts()));
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s=>s.replace(/\s+/g,''));
console.log('COL_COUNT', headers.length);
console.log('COLS', headers.join(','));
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const first = (await rows.nth(0).locator('td').allInnerTexts()).map(s=>s.replace(/\s+/g,''));
console.log('FIRST_ROW', first.join('|'));
// coloring checks
const high = await p.locator('.sa-warn-high').count();
const low = await p.locator('.sa-warn-low').count();
const dull = await p.locator('.sa-tag-dull').count();
const part = await p.locator('.sa-tag-part').count();
console.log('COLOR_HIGH', high, 'COLOR_LOW', low, 'COLOR_DULL', dull, 'COLOR_PART', part);
await p.screenshot({ path: OUT + 'stock_alert_default_20261217.png', fullPage: true });
// filter test: choose 预警类型 = 高库存预警
try {
  const sels = p.locator('.filter-items .ant-select');
  console.log('SELECT_COUNT', await sels.count());
  await sels.nth(3).click({ force: true });
  await p.waitForTimeout(400);
  const opt = p.locator('.ant-select-item-option', { hasText: '高库存预警' }).first();
  console.log('OPT_COUNT', await opt.count());
  await opt.click({ force: true });
  await p.waitForTimeout(400);
  const buttons = await p.locator('.filter-actions .ant-btn').allInnerTexts();
  console.log('BUTTONS', JSON.stringify(buttons));
  await p.locator('.filter-actions .ant-btn').first().click({ force: true });
  await p.waitForTimeout(500);
  console.log('FILTERED_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
  console.log('FILTERED_KPIS', JSON.stringify(await p.locator('.sa-kpi').allInnerTexts()));
} catch (e) { console.log('FILTER_SKIP', e.message.slice(0,120)); }
await p.screenshot({ path: OUT + 'stock_alert_page_20261217.png', fullPage: true });
await b.close();
console.log('PROBE_DONE');
