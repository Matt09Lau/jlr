import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(8000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(700);
await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); });
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(3, await rows.count()); i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);
await p.locator('.ant-btn', { hasText: /^生成计划$/ }).first().click({ force: true });
await p.waitForTimeout(800);
let modal = p.locator('.ant-modal-content:visible').last();
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'Bridge Buy' }).first().click({ force: true });
await p.waitForTimeout(600);
modal = p.locator('.ant-modal-content:visible').last();
console.log('BB_COLS', (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join(','));
console.log('BB_RANGE_SPAN', await modal.locator('span', { hasText: /买断周期/ }).first().innerText().catch(() => 'NONE'));
console.log('BB_FIRST_ROW', (await modal.locator('.ant-table-tbody tr').nth(0).locator('td').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join('|'));
await modal.screenshot({ path: OUT + 'bb_axis_2026_20261217.png' });
// 尝试切到 3 年（容错）
try {
  const sel = modal.locator('.ant-select').first();
  console.log('SELECT_COUNT', await modal.locator('.ant-select').count());
  await sel.click({ force: true });
  await p.waitForTimeout(400);
  await p.locator('.ant-select-item-option', { hasText: /3 年/ }).first().click({ force: true });
  await p.waitForTimeout(600);
  modal = p.locator('.ant-modal-content:visible').last();
  console.log('BB_COLS_3Y', (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join(','));
  console.log('BB_RANGE_SPAN_3Y', await modal.locator('span', { hasText: /买断周期/ }).first().innerText().catch(() => 'NONE'));
  await modal.screenshot({ path: OUT + 'bb_axis_2026_3y_20261217.png' });
} catch (e) { console.log('SELECT_SWITCH_SKIP', e.message.slice(0, 80)); }
// 预计划单条提示
await p.locator('.ant-modal-content:visible').last().locator('.ant-btn', { hasText: /^取 消$/ }).first().click({ force: true }).catch(() => {});
await p.waitForTimeout(400);
await p.locator('.ant-btn', { hasText: /^生成预计划$/ }).first().click({ force: true });
await p.waitForTimeout(700);
modal = p.locator('.ant-modal-content:visible').last();
console.log('PRE_ALERT_COUNT', await modal.locator('.ant-alert').count());
console.log('PRE_ALERTS', JSON.stringify(await modal.locator('.ant-alert').allInnerTexts()));
await modal.screenshot({ path: OUT + 'preplan_single_hint_20261217.png' });
await b.close();
console.log('PROBE_DONE');
