import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const errs = [];
const ctx = await b.newContext({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
const p = await ctx.newPage();
p.setDefaultTimeout(12000);
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2400);
await p.locator('.ant-tabs-tab', { hasText: '已审批' }).click({ force: true });
await p.waitForTimeout(1000);

const genBtn = p.locator('.toolbar-row button').filter({ hasText: /^生成预计划$/ }).first();
console.log('GEN_BTN_COUNT', await p.locator('.toolbar-row button').filter({ hasText: /生成预计划/ }).count());
console.log('ALL_BTN_DISABLED', await genBtn.isDisabled());
await genBtn.hover({ force: true });
await p.waitForTimeout(700);
console.log('GEN_TOOLTIP_NOSEL', (await p.locator('.ant-tooltip-inner').first().innerText().catch(() => '')).trim());

// 无勾选：打开弹窗，检查提示与范围
await genBtn.click({ force: true });
await p.waitForTimeout(700);
const m = p.locator('.ant-modal-content').filter({ hasText: '长周期预测报表' }).first();
const alert = m.locator('.ant-alert-message').first();
console.log('MODAL_TITLE', (await m.locator('.ant-modal-title').innerText()).trim());
console.log('MODAL_ALERT', (await alert.innerText()).trim());
console.log('MODAL_BODY_ROWS_NOSEL', await m.locator('.ant-table-tbody tr.ant-table-row').count());
console.log('MODAL_COLS', JSON.stringify((await m.locator('.ant-table-thead th').allInnerTexts()).map(s => s.trim()).filter(Boolean)));
const mb = await m.boundingBox();
await p.screenshot({ path: OUT + 'iter8_preplan_gen_modal_20261221.png', clip: { x: Math.max(0, mb.x - 20), y: Math.max(0, mb.y - 20), width: mb.width + 40, height: mb.height + 40 } });
await m.locator('button', { hasText: '取 消' }).click({ force: true });
await p.waitForTimeout(400);

// 查询条件下无勾选：JLRC 采购组织筛选
const poSel = p.locator('.filter-items .f-item', { hasText: '采购组织' }).locator('.ant-select').first();
await poSel.click({ force: true });
await p.waitForTimeout(350);
await p.locator('.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option', { hasText: 'JLRC' }).first().click({ force: true });
await p.waitForTimeout(300);
await p.locator('.filter-actions button').filter({ hasText: /搜\s*索/ }).click({ force: true });
await p.waitForTimeout(700);
console.log('FILTERED_TABLE_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count(), 'GEN_DISABLED', await genBtn.isDisabled());
await genBtn.click({ force: true });
await p.waitForTimeout(600);
const m2 = p.locator('.ant-modal-content').filter({ hasText: '长周期预测报表' }).first();
console.log('FILTERED_MODAL_ROWS', await m2.locator('.ant-table-tbody tr.ant-table-row').count());
await m2.locator('button', { hasText: '取 消' }).click({ force: true });
await p.waitForTimeout(300);

// 勾选 2 行（带查询条件）→ 仅勾选
const cbs = p.locator('.ant-table-tbody tr.ant-table-row .ant-checkbox-input');
await cbs.nth(0).check({ force: true });
await cbs.nth(1).check({ force: true });
await p.waitForTimeout(300);
await genBtn.hover({ force: true });
await p.waitForTimeout(700);
console.log('GEN_TOOLTIP_SEL', (await p.locator('.ant-tooltip-inner').first().innerText().catch(() => '')).trim());
await genBtn.click({ force: true });
await p.waitForTimeout(600);
const m3 = p.locator('.ant-modal-content').filter({ hasText: '长周期预测报表' }).first();
console.log('SELECTED_MODAL_ROWS', await m3.locator('.ant-table-tbody tr.ant-table-row').count());
// 实际生成
await m3.locator('button', { hasText: /^生成预计划$/ }).last().click({ force: true });
await p.waitForTimeout(800);
console.log('GEN_DONE', (await p.locator('.ant-modal-content').filter({ hasText: '长周期预测报表' }).first().innerText()).replace(/\s+/g, ' ').slice(0, 140));
await p.locator('.ant-modal-content button', { hasText: '完 成' }).last().click({ force: true });
await p.waitForTimeout(300);

// 无数据查询条件 → 按钮置灰 + tooltip
const cbs2 = p.locator('.ant-table-tbody tr.ant-table-row .ant-checkbox-input');
await cbs2.nth(0).uncheck({ force: true });
await cbs2.nth(1).uncheck({ force: true });
await p.locator('.filter-actions button').filter({ hasText: /重\s*置/ }).click({ force: true });
await p.waitForTimeout(600);
await p.locator('.filter-items input[placeholder="配件名称"]').first().fill('ZZZZ-NO-DATA');
await p.locator('.filter-actions button').filter({ hasText: /搜\s*索/ }).click({ force: true });
await p.waitForTimeout(700);
console.log('NODATA_GEN_DISABLED', await genBtn.isDisabled());
await genBtn.hover({ force: true }).catch(() => {});
await p.waitForTimeout(700);
console.log('NODATA_TOOLTIP', (await p.locator('.ant-tooltip-inner').first().innerText().catch(() => '')).trim());

console.log('ERRORS', errs.length, errs.slice(0, 5));
await b.close();
console.log('PROBE_FINAL_DONE');
