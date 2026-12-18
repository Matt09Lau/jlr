import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 2 });
p.setDefaultTimeout(20000);
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#po-atb', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1600);
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
const n = await rows.count();
let idx = 0;
for (let i = 0; i < n; i++) {
  if ((await rows.nth(i).innerText()).replace(/\s+/g, '').includes('JX9A5K019AB')) { idx = i; break; }
}
await rows.nth(idx).locator('span.link-btn', { hasText: '详情' }).first().click();
await p.waitForTimeout(900);
const modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
const marked = await modal.evaluate(el => {
  const tr = Array.from(el.querySelectorAll('tr')).find(r => r.innerText.includes('原始预测值'));
  if (!tr) return false;
  tr.style.outline = '4px solid #ff3b30';
  tr.style.outlineOffset = '-4px';
  return true;
});
console.log('MARKED', marked);
await modal.screenshot({ path: OUT + 'mpqfree_atb_detail_box_20261218.png' });
await b.close();
console.log('BOX_SHOT_DONE');
