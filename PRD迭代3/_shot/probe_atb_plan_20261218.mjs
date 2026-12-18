import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(9000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });

async function hideAlerts() { await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); }); }

// ---------- 1) 长周期预测报表 · 已审批 · 生成计划入口 ----------
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(700);
await hideAlerts();
// 勾选前3行，激活"生成计划"
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('FC_ROWS', await rows.count());
for (let i = 0; i < Math.min(3, await rows.count()); i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(500);
await hideAlerts();
const genBtn = p.locator('.ant-btn', { hasText: /^生成计划$/ }).first();
console.log('GEN_BTN_COUNT', await genBtn.count(), 'disabled=', await genBtn.isDisabled().catch(() => '?'));
await p.screenshot({ path: OUT + 'atb_plan_entry_20261218.png' });

// ---------- 2) 生成计划弹窗 · 计划类型选择（初始） ----------
await genBtn.click({ force: true });
await p.waitForTimeout(700);
let modal = p.locator('.ant-modal-content:visible').last();
console.log('MODAL_TITLE', (await modal.locator('.ant-modal-title').innerText()).trim());
const radios = await modal.locator('label.ant-radio-button-wrapper').allInnerTexts();
console.log('RADIOS', radios.map(s => s.replace(/\s+/g, '')).join(','));
console.log('INIT_EMPTY', await modal.locator('.ant-empty').count());
await modal.screenshot({ path: OUT + 'atb_plan_modal_type_20261218.png' });

// ---------- 3) ATB 分支：按 EOP 年份自动确定买断区间 ----------
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'All Time Buy' }).first().click({ force: true });
await p.waitForTimeout(700);
modal = p.locator('.ant-modal-content:visible').last();
console.log('ATB_TABLE', await modal.locator('.ant-table').count());
console.log('ATB_COLS', (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join(','));
console.log('ATB_GENBTN', (await modal.locator('.ant-btn-primary').last().innerText()).trim());
await modal.screenshot({ path: OUT + 'atb_plan_modal_atb_20261218.png' });

// ---------- 4) BB 分支：选买断年数 ----------
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'Bridge Buy' }).first().click({ force: true });
await p.waitForTimeout(600);
modal = p.locator('.ant-modal-content:visible').last();
const fi = modal.locator('.ant-form-item').filter({ hasText: '买断年数' }).last();
console.log('BB_SELECT_IN_FORM', await fi.locator('.ant-select').count());
await fi.locator('.ant-select').first().click({ force: true });
await p.waitForTimeout(400);
const opts = await p.locator('.ant-select-item-option').allInnerTexts();
console.log('BB_OPTIONS', opts.map(s => s.replace(/\s+/g, '')).join(','));
await p.locator('.ant-select-item-option').filter({ hasText: /3 年/ }).first().click({ force: true });
await p.waitForTimeout(700);
modal = p.locator('.ant-modal-content:visible').last();
console.log('BB_TABLE', await modal.locator('.ant-table').count());
console.log('BB_COLS', (await modal.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join(','));
console.log('BB_RANGE', await modal.locator('span', { hasText: /买断周期/ }).first().innerText().catch(() => 'NONE'));
await modal.screenshot({ path: OUT + 'atb_plan_modal_bb_20261218.png' });

// ---------- 5) All time buy 跟踪报表 · 有效ATB 标签 ----------
await p.goto(pathToFileURL(H).href + '#all-time-buy-report', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);
await hideAlerts();
const tagCols = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('ATB_REPORT_COLS_HEAD', tagCols.slice(0, 16).join(','));
console.log('ATB_REPORT_HAS_VALID', tagCols.includes('有效ATB'), 'HAS_PREV', tagCols.includes('上一个版本有效ATB'));
const greenTags = await p.locator('.ant-table-tbody .ant-tag-green').count();
console.log('ATB_GREEN_TAGS', greenTags);
await p.screenshot({ path: OUT + 'atb_report_tag_20261218.png' });

await b.close();
console.log('=== DONE ===');
