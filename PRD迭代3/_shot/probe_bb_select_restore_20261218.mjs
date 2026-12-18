import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 } });
p.setDefaultTimeout(8000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(600);
await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); });
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(3, await rows.count()); i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);
await p.locator('.ant-btn', { hasText: /^生成计划$/ }).first().click({ force: true });
await p.waitForTimeout(700);
await p.locator('label.ant-radio-button-wrapper').filter({ hasText: 'Bridge Buy' }).first().click({ force: true });
await p.waitForTimeout(600);
let modal = p.locator('.ant-modal-content:visible').last();
// 1) 控件恢复：买断年数 form-item 里应有 .ant-select
const fi = modal.locator('.ant-form-item').filter({ hasText: '买断年数' }).last();
console.log('SELECT_IN_FORM', await fi.locator('.ant-select').count());
console.log('SELECT_PLACEHOLDER', await fi.locator('.ant-select input').first().getAttribute('placeholder').catch(() => 'NONE'));
console.log('SELECT_TEXT', (await fi.innerText()).replace(/\s+/g, ' '));
// 2) 默认未选中：表格应隐藏，显示空提示；生成按钮禁用
console.log('TABLES_INIT', await modal.locator('.ant-table').count());
console.log('EMPTY_HINT', await modal.locator('.ant-empty').filter({ hasText: '请先选择买断年数' }).count());
console.log('GEN_BTN_INIT', (await modal.locator('.ant-btn-primary').last().innerText()).trim(), 'disabled=', await modal.locator('.ant-btn-primary').last().isDisabled());
await modal.screenshot({ path: OUT + 'bb_select_restore_init_20261218.png' });
// 3) 打开下拉选 3 年
await fi.locator('.ant-select').first().click({ force: true });
await p.waitForTimeout(400);
const opts = await p.locator('.ant-select-item-option').allInnerTexts();
console.log('OPTIONS', opts.map(s => s.replace(/\s+/g, '')).join(','));
await p.locator('.ant-select-item-option').filter({ hasText: /3 年/ }).first().click({ force: true });
await p.waitForTimeout(600);
modal = p.locator('.ant-modal-content:visible').last();
console.log('TABLES_AFTER', await modal.locator('.ant-table').count());
console.log('BB_COLS', (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join(','));
console.log('BB_RANGE', await modal.locator('span', { hasText: /买断周期/ }).first().innerText().catch(() => 'NONE'));
console.log('GEN_BTN_AFTER', (await modal.locator('.ant-btn-primary').last().innerText()).trim(), 'disabled=', await modal.locator('.ant-btn-primary').last().isDisabled());
await modal.screenshot({ path: OUT + 'bb_select_restore_3y_20261218.png' });
await b.close();
