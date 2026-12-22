import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(30000);
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(600);
await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); });

// 1) 新入口：已审批页工具栏按钮顺序，红框标「生成计划」
await p.locator('.toolbar-row .ant-btn', { hasText: /^生成计划$/ }).first().evaluate(el => {
  el.style.outline = '4px solid #ff3b30';
  el.style.outlineOffset = '3px';
});
await p.screenshot({ path: OUT + 'prd8_entry_new_20261222.png', clip: { x: 0, y: 0, width: 2200, height: 460 } });

// 勾选 3 个配件
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(3, await rows.count()); i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);
await p.locator('.ant-btn', { hasText: /^生成计划$/ }).first().click({ force: true });
await p.waitForTimeout(700);
let modal = p.locator('.ant-modal-content:visible').last();

// 2) 计划类型顺序（Bridge Buy 在前、All Time Buy 在后，均未选中）
await modal.screenshot({ path: OUT + 'prd8_plan_type_20261222.png', clip: { x: 0, y: 0, width: 1240, height: 210 } });

// 3) ATB 明细（无小数，红框标年份预测值）
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'All Time Buy' }).first().click({ force: true });
await p.waitForTimeout(500);
modal = p.locator('.ant-modal-content:visible').last();
await modal.locator('.ant-table-tbody tr.ant-table-row').first().locator('td').evaluateAll(els => {
  els.slice(4, 12).forEach(el => {
    el.style.outline = '4px solid #ff3b30';
    el.style.outlineOffset = '-3px';
  });
});
await modal.screenshot({ path: OUT + 'prd8_plan_atb_20261222.png' });

// 4) BB 明细（选 3 年，无小数）
await modal.locator('label.ant-radio-button-wrapper').filter({ hasText: 'Bridge Buy' }).first().click({ force: true });
await p.waitForTimeout(500);
modal = p.locator('.ant-modal-content:visible').last();
await modal.locator('.ant-select').first().click({ force: true });
await p.waitForTimeout(350);
await p.locator('.ant-select-item-option').filter({ hasText: /3 年/ }).first().click({ force: true });
await p.waitForTimeout(500);
modal = p.locator('.ant-modal-content:visible').last();
await modal.screenshot({ path: OUT + 'prd8_plan_bb_20261222.png' });
console.log('SHOT_DONE');
await b.close();
