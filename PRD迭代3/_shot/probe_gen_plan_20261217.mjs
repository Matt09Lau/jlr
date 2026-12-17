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

// 切到已审批页签
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(700);
console.log('TAB', await p.locator('.ant-tabs-tab-active').first().innerText().catch(() => '?'));

// 顶部 alert 可能拦截点击
await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); });
// 勾选前 3 行
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
const n = Math.min(3, await rows.count());
for (let i = 0; i < n; i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);

const genBtn = p.locator('.ant-btn', { hasText: /^生成计划$/ }).first();
console.log('GEN_BTN_COUNT', await p.locator('.ant-btn', { hasText: /^生成计划$/ }).count(), 'DISABLED', await genBtn.isDisabled().catch(() => '?'));
await genBtn.click({ force: true });
await p.waitForTimeout(900);

let modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
console.log('MODAL_TITLE', await modal.locator('.ant-modal-title').innerText().catch(() => '?'));
console.log('RADIOS', (await modal.locator('label.ant-radio-button-wrapper, .ant-radio-button-wrapper').allInnerTexts()).join(' | '));
console.log('RADIO_HTML', (await modal.locator('.ant-radio-group').first().innerHTML().catch(()=>'?')).slice(0,500));
console.log('BB_TABLE_COLS', (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s=>s.replace(/\s+/g,'')).join(','));
console.log('BB_ROWS', await modal.locator('.ant-table-tbody tr').count());
await modal.screenshot({ path: OUT + 'gen_plan_bb_20261217.png' });

// 切到 All Time Buy
await modal.locator('label.ant-radio-button-wrapper, .ant-radio-button-wrapper').filter({ hasText: 'All Time Buy' }).first().click({ force: true });
await p.waitForTimeout(700);
modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
const atbCols = (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s=>s.replace(/\s+/g,''));
console.log('ATB_TABLE_COLS', atbCols.join(','));
const atbRows = await modal.locator('.ant-table-tbody tr').count();
console.log('ATB_ROWS', atbRows);
const firstRow = (await modal.locator('.ant-table-tbody tr').nth(0).locator('td').allInnerTexts()).map(s=>s.replace(/\s+/g,''));
console.log('ATB_FIRST_ROW', firstRow.join('|'));
await modal.screenshot({ path: OUT + 'gen_plan_atb_20261217.png' });

// 生成 ATB
await modal.locator('.ant-btn-primary', { hasText: /生成 All Time Buy 计划/ }).first().click({ force: true });
await p.waitForTimeout(900);
modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
console.log('ATB_DONE', (await modal.innerText()).replace(/\s+/g,' ').slice(0, 300));
await modal.screenshot({ path: OUT + 'gen_plan_atb_done_20261217.png' });
await b.close();
console.log('PROBE_DONE');
