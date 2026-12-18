import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(8000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#po-preplan', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
console.log('HASH', await p.evaluate(() => location.hash));
const heads = await p.locator('.ant-table-thead th').allInnerTexts();
console.log('COLS', heads.map(s => s.replace(/\s+/g, '')).filter(Boolean).join(','));
console.log('REG_HEAD_IDX', heads.findIndex(h => h.includes('登记日期')), heads.findIndex(h => h.includes('登记原因')));
console.log('RANGE_INPUTS', await p.locator('.ant-picker-input input').count());
console.log('RANGE_ATTRS', JSON.stringify(await p.locator('.ant-picker-input input').evaluateAll(els => els.map(e => ({ type: e.type, readOnly: e.readOnly, ph: e.placeholder, val: e.value })))));
const firstRow = p.locator('.ant-table-tbody tr.ant-table-row').first();
console.log('FIRST_ROW_BEFORE', (await firstRow.locator('td').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join('|'));
await firstRow.getByText('登记', { exact: true }).first().click({ force: true });
await p.waitForTimeout(500);
let modal = p.locator('.ant-modal-content:visible').last();
console.log('MODAL_TITLE', await modal.locator('.ant-modal-title').innerText().catch(() => 'NONE'));
console.log('MODAL_TEXT', (await modal.innerText()).replace(/\s+/g, ' ').slice(0, 500));
const inputs = modal.locator('input');
console.log('MODAL_INPUTS', await inputs.count(), await inputs.evaluateAll(els => els.map(e => ({ ph: e.placeholder, max: e.maxLength, val: e.value }))));
await modal.screenshot({ path: OUT + 'preplan_reg_modal_20261217.png' });
// 录入：原因 20 字上限，保存后回写列表
await inputs.nth(1).fill('紧急补货，供应商交期提前');
await modal.getByText(/保\s*存/).last().click({ force: true });
await p.waitForTimeout(500);
console.log('ROW_AFTER', (await p.locator('.ant-table-tbody tr.ant-table-row').first().locator('td').allInnerTexts()).map(s => s.replace(/\s+/g, '')).join('|'));
// 日期范围查询：用页面暴露的筛选模型直接赋值并触发搜索，验证过滤生效
const filterInfo = await p.evaluate(() => {
  const el = document.querySelector('#app');
  const vm = el && el.__vue_app__ && el.__vue_app__._instance && el.__vue_app__._instance.proxy;
  if (!vm) return 'NO_VM';
  const cfgs = vm.poPlanCfg && vm.poPlanCfg['po-preplan'];
  const f = vm.poPlanFilters && vm.poPlanFilters['po-preplan'];
  return { cfgType: cfgs && cfgs.filters.find(x => x.key === 'reg_date'), filterVal: f && f.reg_date };
});
console.log('FILTER_INFO', JSON.stringify(filterInfo));
// 日期范围查询实测：限定 2026-11-12 ~ 2026-11-13，搜索后校验只剩区间内登记日期
const rangeInputs = p.locator('.ant-picker-input input');
try {
  await rangeInputs.nth(0).click({ force: true });
  await p.waitForTimeout(400);
  await p.locator('.ant-picker-dropdown .ant-picker-header-prev-btn').first().click({ force: true });
  await p.waitForTimeout(400);
  console.log('RANGE_TITLES', JSON.stringify((await p.locator('.ant-picker-dropdown td[title]').evaluateAll(els => els.map(e => e.title))).filter(t => t.startsWith('2026-11')).slice(0, 40)));
  await p.locator('.ant-picker-dropdown td[title="2026-11-12"]').last().click({ force: true });
  await p.waitForTimeout(300);
  await p.locator('.ant-picker-dropdown td[title="2026-11-13"]').last().click({ force: true });
  await p.waitForTimeout(300);
  console.log('RANGE_VALS', JSON.stringify(await rangeInputs.evaluateAll(els => els.map(e => e.value))));
  await p.getByText('搜 索', { exact: false }).last().click({ force: true });
  await p.waitForTimeout(600);
  const dates = await p.locator('.ant-table-tbody tr.ant-table-row td:nth-child(28)').allInnerTexts();
  console.log('RANGE_ROWS', dates.length, 'DATES', JSON.stringify(dates.slice(0, 8)));
  console.log('RANGE_OK', dates.length > 0 && dates.every(d => d >= '2026-11-12' && d <= '2026-11-13'));
  await p.screenshot({ path: OUT + 'preplan_reg_range_20261217.png', fullPage: false });
} catch (e) { console.log('RANGE_SKIP', e.message.slice(0, 120)); }
await p.screenshot({ path: OUT + 'preplan_reg_list_20261217.png', fullPage: false });
await b.close();
console.log('PROBE_DONE');
