import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 } });
p.setDefaultTimeout(8000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE_ERR:', m.text().slice(0, 200)); });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(600);
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(3, await rows.count()); i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);
await p.locator('.ant-btn', { hasText: /^生成计划$/ }).first().click({ force: true });
await p.waitForTimeout(700);
await p.locator('label.ant-radio-button-wrapper').filter({ hasText: 'Bridge Buy' }).first().click({ force: true });
await p.waitForTimeout(600);
// 找到含"买断年数"label 的 form-item，输出其完整 HTML
const fi = p.locator('.ant-form-item').filter({ hasText: '买断年数' }).last();
console.log('FORM_ITEM_COUNT', await p.locator('.ant-form-item').filter({ hasText: '买断年数' }).count());
console.log('FORM_ITEM_HTML', (await fi.innerHTML().catch(() => 'NONE')).slice(0, 1500));
console.log('ALL_ANT_SELECT_IN_DOM', await p.locator('.ant-select').count());
console.log('SELECT_IN_MODAL', await p.locator('.ant-modal-content:visible .ant-select').count());
// 检查 label 后面紧跟内容
console.log('LABEL_TEXT', (await fi.innerText().catch(() => 'NONE')).replace(/\s+/g, ' '));
await b.close();
