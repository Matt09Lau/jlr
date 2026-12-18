import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(20000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });

await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(700);
await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); });
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
const n = Math.min(3, await rows.count());
for (let i = 0; i < n; i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);

const genBtn = p.locator('.ant-btn', { hasText: /^生成计划$/ }).first();
await genBtn.click({ force: true });
await p.waitForTimeout(900);
let modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
console.log('MODAL_TITLE', await modal.locator('.ant-modal-title').innerText().catch(() => '?'));
console.log('RADIO_ORDER', (await modal.locator('label.ant-radio-button-wrapper').allInnerTexts()).join(' | '));
console.log('RADIO_CHECKED_COUNT', await modal.locator('.ant-radio-button-wrapper-checked').count());
console.log('EMPTY_HINT', (await modal.locator('.ant-empty-description').innerText().catch(() => 'NONE')));
console.log('TABLE_COUNT_AT_INIT', await modal.locator('.ant-table').count());
const primary = modal.locator('.ant-btn-primary').first();
console.log('PRIMARY_TEXT_AT_INIT', (await primary.innerText().catch(() => '?')));
console.log('PRIMARY_DISABLED_AT_INIT', await primary.isDisabled().catch(() => '?'));
await modal.screenshot({ path: OUT + 'gen_plan_no_default_20261217.png' });

// 选 ATB
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'All Time Buy' }).first().click({ force: true });
await p.waitForTimeout(700);
modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
console.log('ATB_RADIO_CHECKED', await modal.locator('.ant-radio-button-wrapper-checked').allInnerTexts().then(a => a.join('|')));
console.log('ATB_TABLE_COUNT', await modal.locator('.ant-table').count(), 'ATB_ROWS', await modal.locator('.ant-table-tbody tr').count());
console.log('ATB_PRIMARY_TEXT', (await modal.locator('.ant-btn-primary').first().innerText().catch(() => '?')));
await modal.screenshot({ path: OUT + 'gen_plan_atb_selected_20261217.png' });

// 切 BB
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'Bridge Buy' }).first().click({ force: true });
await p.waitForTimeout(700);
modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
console.log('BB_RADIO_CHECKED', await modal.locator('.ant-radio-button-wrapper-checked').allInnerTexts().then(a => a.join('|')));
console.log('BB_SELECT_COUNT', await modal.locator('.ant-select').count(), 'BB_TABLE_COUNT', await modal.locator('.ant-table').count());
console.log('BB_PRIMARY_TEXT', (await modal.locator('.ant-btn-primary').first().innerText().catch(() => '?')));
await modal.screenshot({ path: OUT + 'gen_plan_bb_selected_20261217.png' });

// 关闭弹窗，打开预计划弹窗看提示
await modal.locator('.ant-btn', { hasText: /^取 消$/ }).first().click({ force: true });
await p.waitForTimeout(400);
const preBtn = p.locator('.ant-btn', { hasText: /^生成预计划$/ }).first();
console.log('PRE_BTN_COUNT', await p.locator('.ant-btn', { hasText: /^生成预计划$/ }).count());
await preBtn.click({ force: true });
await p.waitForTimeout(700);
modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
console.log('PRE_MODAL_TITLE', await modal.locator('.ant-modal-title').innerText().catch(() => '?'));
const alerts = await modal.locator('.ant-alert').allInnerTexts();
console.log('PRE_ALERTS', JSON.stringify(alerts));
await modal.screenshot({ path: OUT + 'preplan_dual_hint_20261217.png' });
await b.close();
console.log('PROBE_DONE');
