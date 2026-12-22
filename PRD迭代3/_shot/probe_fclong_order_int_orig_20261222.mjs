import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 } });
p.setDefaultTimeout(30000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(600);
await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); });
const btns = p.locator('.toolbar-row .ant-btn:visible');
console.log('TOOLBAR', (await btns.allInnerTexts()).map(s => s.replace(/\s+/g, ' ').trim()).join(' | '));
// 勾选 3 个配件
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(3, await rows.count()); i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);
await p.locator('.ant-btn', { hasText: /^生成计划$/ }).first().click({ force: true });
await p.waitForTimeout(700);
let modal = p.locator('.ant-modal-content:visible').last();
console.log('RADIO_ORDER', (await modal.locator('label.ant-radio-button-wrapper').allInnerTexts()).map(s => s.trim()).join(' | '));
await modal.screenshot({ path: OUT + 'fclong_radio_order_20261222.png' });
// ATB 明细：检查无小数
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'All Time Buy' }).first().click({ force: true });
await p.waitForTimeout(500);
modal = p.locator('.ant-modal-content:visible').last();
const atbCells = await modal.locator('.ant-table-tbody tr').first().locator('td').allInnerTexts();
console.log('ATB_FIRST_ROW', atbCells.map(s => s.replace(/\s+/g, '')).join('|'));
console.log('ATB_HAS_DECIMAL', atbCells.some(s => /\d+\.\d+/.test(s)));
await modal.screenshot({ path: OUT + 'fclong_atb_int_20261222.png' });
// BB 明细：选 3 年，检查无小数
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'Bridge Buy' }).first().click({ force: true });
await p.waitForTimeout(500);
modal = p.locator('.ant-modal-content:visible').last();
await modal.locator('.ant-select').first().click({ force: true });
await p.waitForTimeout(350);
await p.locator('.ant-select-item-option').filter({ hasText: /3 年/ }).first().click({ force: true });
await p.waitForTimeout(500);
modal = p.locator('.ant-modal-content:visible').last();
const bbCells = await modal.locator('.ant-table-tbody tr').first().locator('td').allInnerTexts();
console.log('BB_COLS', (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join(','));
console.log('BB_FIRST_ROW', bbCells.map(s => s.replace(/\s+/g, '')).join('|'));
console.log('BB_HAS_DECIMAL', bbCells.some(s => /\d+\.\d+/.test(s)));
await modal.screenshot({ path: OUT + 'fclong_bb_int_20261222.png' });
await p.locator('.ant-modal-close').last().click({ force: true }).catch(() => {});
await p.waitForTimeout(400);
await b.close();
