import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const ctx = await b.newContext({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
const p = await ctx.newPage();
p.setDefaultTimeout(12000);
const errs = [];
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2500);

const rows = () => p.locator('.ant-table-tbody tr.ant-table-row');
console.log('FC_LONG_ROWS_TAB0', await rows().count());

// 1) 筛选项
const labels = (await p.locator('.filter-items .f-label').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('FILTERS', labels.length, JSON.stringify(labels));
console.log('HAS_PURCH_ORG_FILTER', labels.includes('采购组织'));

// 2) 批量圆整按钮（未勾选）
const batchBtn = p.locator('.toolbar-row button', { hasText: '批量圆整' }).first();
console.log('BATCH_BTN_TEXT', (await batchBtn.innerText()).trim(), 'DISABLED', await batchBtn.isDisabled(), 'TITLE', await batchBtn.getAttribute('title'), 'HTML', (await batchBtn.evaluate(e=>e.outerHTML)).slice(0,180));
await batchBtn.click({ force: true });
await p.waitForTimeout(600);
const m1 = p.locator('.ant-modal-content').filter({ hasText: '稀疏件圆整策略' }).first();
console.log('MODAL1_TITLE', (await m1.locator('.ant-modal-title').innerText()).trim());
console.log('MODAL1_BODY', (await m1.innerText()).replace(/\s+/g, ' ').slice(0, 260));
await p.screenshot({ path: OUT + 'preplan_24_batch_unselected_20261220.png', fullPage: false });
await m1.locator('button', { hasText: '取 消' }).click({ force: true });
await p.waitForTimeout(400);

// 3) 采购组织筛选：JLRC
const poSel = p.locator('.filter-items .f-item', { hasText: '采购组织' }).locator('.ant-select').first();
await poSel.click({ force: true });
await p.waitForTimeout(400);
const opts = await p.locator('.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option').allInnerTexts();
console.log('PURCH_ORG_OPTIONS', JSON.stringify(opts));
await p.locator('.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option', { hasText: 'JLRC' }).first().click({ force: true });
await p.waitForTimeout(300);
await p.locator('.filter-actions button').filter({ hasText: /搜\s*索/ }).click({ force: true });
await p.waitForTimeout(700);
const nJlrc = await rows().count();
console.log('ROWS_AFTER_JLRC_FILTER', nJlrc, 'BTN_TITLE_FILTERED', await batchBtn.getAttribute('title'));
await batchBtn.click({ force: true });
await p.waitForTimeout(600);
const m1b = p.locator('.ant-modal-content').filter({ hasText: '稀疏件圆整策略' }).first();
console.log('MODAL1B_BODY', (await m1b.innerText()).replace(/\s+/g, ' ').slice(0, 200));
await m1b.locator('button', { hasText: '取 消' }).click({ force: true });
await p.waitForTimeout(300);
await p.locator('.filter-actions button').filter({ hasText: /重\s*置/ }).click({ force: true });
await p.waitForTimeout(700);
console.log('ROWS_AFTER_RESET', await rows().count());

// 4) 勾选 2 行 → 批量圆整（有勾选）
const cbs = p.locator('.ant-table-tbody tr.ant-table-row .ant-checkbox-input');
await cbs.nth(0).check({ force: true });
await cbs.nth(1).check({ force: true });
await p.waitForTimeout(300);
console.log('BATCH_BTN_SELECTED', (await batchBtn.innerText()).trim(), 'TITLE', await batchBtn.getAttribute('title'));
await batchBtn.click({ force: true });
await p.waitForTimeout(600);
const m1c = p.locator('.ant-modal-content').filter({ hasText: '稀疏件圆整策略' }).first();
console.log('MODAL1C_BODY', (await m1c.innerText()).replace(/\s+/g, ' ').slice(0, 200));
await m1c.locator('button', { hasText: '取 消' }).click({ force: true });
await p.waitForTimeout(300);

// 5) 切到「已审批」页签
await p.locator('.ant-tabs-tab', { hasText: '已审批' }).click({ force: true });
await p.waitForTimeout(1000);
const nAppr = await rows().count();
console.log('ROWS_APPROVED_TAB', nAppr);
console.log('BATCH_BTN_TAB', (await batchBtn.innerText()).trim(), 'DISABLED', await batchBtn.isDisabled());
// 勾选 3 行已审批
const cbs2 = p.locator('.ant-table-tbody tr.ant-table-row .ant-checkbox-input');
if (nAppr > 0) { await cbs2.nth(0).check({ force: true }); await cbs2.nth(1).check({ force: true }); await cbs2.nth(2).check({ force: true }); }
await p.waitForTimeout(400);

// 6) 生成预计划弹窗
const genBtn = p.locator('.toolbar-row button', { hasText: /^生成预计划$/ }).first();
console.log('GEN_BTN_DISABLED', await genBtn.isDisabled());
await genBtn.click({ force: true });
await p.waitForTimeout(900);
const m2 = p.locator('.ant-modal-content').filter({ hasText: '长周期预测报表' }).first();
console.log('MODAL2_TITLE', (await m2.locator('.ant-modal-title').innerText()).trim());
const m2txt = (await m2.innerText()).replace(/\s+/g, ' ');
console.log('MODAL2_ALERT_HEAD', m2txt.slice(0, 420));
const heads = (await m2.locator('.ant-table-thead th').allInnerTexts()).map(s => s.trim()).filter(Boolean);
console.log('MODAL2_COLS', JSON.stringify(heads));
const hitRows = m2.locator('.ant-table-tbody tr.fc-pre-hit-row');
console.log('MODAL2_HIT_ROWS', await hitRows.count(), 'TOTAL_BODY_ROWS', await m2.locator('.ant-table-tbody tr.ant-table-row').count());
const firstHit = await hitRows.first().locator('td').allInnerTexts();
console.log('MODAL2_FIRST_HIT', JSON.stringify(firstHit.slice(0, 8).map(s => s.trim())));
// 未命中行
const allTr = m2.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(await allTr.count(), 6); i++) {
  const t = (await allTr.nth(i).locator('td').allInnerTexts()).map(s => s.trim());
  console.log('  ROW', i, JSON.stringify([t[0], t[1], t[2], t[3], t[4], t[5]]));
}
await p.screenshot({ path: OUT + 'preplan_24_gen_modal_20261220.png', fullPage: false });

// 7) 点击生成（无视拦截，照常生成）
await m2.locator('.ant-modal-footer button, button').filter({ hasText: /^生成预计划$/ }).last().click({ force: true });
await p.waitForTimeout(900);
const m2b = p.locator('.ant-modal-content').filter({ hasText: '长周期预测报表' }).first();
const m2btxt = (await m2b.innerText()).replace(/\s+/g, ' ');
console.log('MODAL2_DONE_HEAD', m2btxt.slice(0, 220));
await p.screenshot({ path: OUT + 'preplan_24_gen_done_20261220.png', fullPage: false });
// 完成
await m2b.locator('button', { hasText: '完 成' }).click({ force: true }).catch(() => {});
await p.waitForTimeout(400);
await p.locator('.ant-modal-content button', { hasText: '完 成' }).last().click({ force: true }).catch(() => {});
await p.waitForTimeout(500);

// 8) 前往预计划页
await p.goto(pathToFileURL(H).href + '#po-preplan', { waitUntil: 'load' });
await p.waitForTimeout(1800);
const pl = (await p.locator('.filter-items .f-label').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('PREPLAN_FILTERS', JSON.stringify(pl));
const plHead = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, '')).filter(Boolean);
console.log('PREPLAN_HEADERS', plHead.length, JSON.stringify(plHead.slice(0, 12)), '...', JSON.stringify(plHead.filter(h => /登记|计算策略|操作/.test(h))));
const plRows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('PREPLAN_ROWS', await plRows.count());
for (let i = 0; i < Math.min(await plRows.count(), 4); i++) {
  const t = (await plRows.nth(i).locator('td').allInnerTexts()).map(s => s.trim());
  console.log('  PLROW', i, JSON.stringify(t.slice(0, 4)), 'calc=', JSON.stringify(t[t.length - 4]), 'reg=', JSON.stringify(t.slice(-3)));
}
await p.screenshot({ path: OUT + 'preplan_24_preplan_list_20261220.png', fullPage: false });
console.log('ERRORS', errs.length, errs.slice(0, 5));
await b.close();
console.log('PROBE_DONE');
