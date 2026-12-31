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
async function redBox(locator, label) {
  const box = await locator.boundingBox();
  console.log(label, 'BOX', JSON.stringify(box));
  await locator.evaluate((el) => {
    el.style.outline = '4px solid #ff0000';
    el.style.outlineOffset = '3px';
    el.style.boxShadow = '0 0 0 8px rgba(255,0,0,0.18)';
    el.style.position = 'relative';
    el.style.zIndex = '9999';
  });
}

// ---------- 原入口：一次买断预测结果页 · 生成All time buy计划 ----------
await p.goto(pathToFileURL(H).href + '#fc-buyout', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);
await hideAlerts();
const oldBtn = p.locator('.ant-btn', { hasText: /生成All time buy计划/ }).first();
console.log('OLD_BTN_COUNT', await oldBtn.count(), 'disabled=', await oldBtn.isDisabled().catch(() => '?'));
const rows0 = p.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(2, await rows0.count()); i++) {
  await rows0.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);
await hideAlerts();
await redBox(oldBtn, 'OLD_ATB');
await p.screenshot({ path: OUT + 'atb_entry_old_20261221.png' });

// ---------- 新入口：长周期预测报表（已审批）· 生成计划 ----------
await p.goto(pathToFileURL(H).href + '#fc-long', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);
await p.getByText('已审批', { exact: true }).first().click().catch(() => {});
await p.waitForTimeout(700);
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
for (let i = 0; i < Math.min(3, await rows.count()); i++) {
  await rows.nth(i).locator('input[type=checkbox]').first().check({ force: true }).catch(() => {});
}
await p.waitForTimeout(400);
await hideAlerts();
const genBtn = p.locator('.ant-btn', { hasText: /^生成计划$/ }).first();
console.log('NEW_BTN_COUNT', await genBtn.count(), 'disabled=', await genBtn.isDisabled().catch(() => '?'));
await redBox(genBtn, 'NEW_PLAN');
await p.screenshot({ path: OUT + 'atb_entry_new_20261221.png' });

await b.close();
console.log('=== DONE ===');
