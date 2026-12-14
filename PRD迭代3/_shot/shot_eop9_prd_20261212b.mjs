import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 }, deviceScaleFactor: 2 });
p.setDefaultTimeout(20000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
async function go(hash) {
  await p.goto(pathToFileURL(H).href + '#' + hash, { waitUntil: 'load' });
  await p.reload({ waitUntil: 'load' });
  await p.waitForTimeout(1500);
}
async function findRow(txt) {
  const rows = p.locator('.ant-table-tbody tr.ant-table-row');
  const n = await rows.count();
  for (let i = 0; i < n; i++) {
    const t = (await rows.nth(i).innerText()).replace(/\s+/g, '');
    if (t.includes(txt)) return i;
  }
  return 0;
}

// 停产 2020 的演示配件，替换 PRD 中原 2027 示例
const DEMO = 'JX9A5K019AB';

// 1. All Time Buy 列表
await go('po-atb');
let i = await findRow(DEMO);
console.log('ATB_ROW', i, (await p.locator('.ant-table-tbody tr.ant-table-row').nth(i).innerText()).replace(/\s+/g, ' ').slice(0, 220));
await p.evaluate(() => { document.querySelectorAll('.ant-table-content, .ant-table-body').forEach(el => { el.scrollLeft = 350; }); });
await p.waitForTimeout(400);
await p.screenshot({ path: OUT + 'eop9b_atb_list_20261212.png' });

// 2. All Time Buy 计算详情
await p.locator('.ant-table-tbody tr.ant-table-row').nth(i).locator('span.link-btn', { hasText: '详情' }).first().click();
await p.waitForTimeout(900);
let modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
console.log('ATB_DETAIL', (await modal.innerText()).replace(/\s+/g, ' ').slice(0, 260));
await modal.screenshot({ path: OUT + 'eop9b_atb_detail_20261212.png' });
await p.locator('.ant-modal-close').last().click().catch(() => {});
await p.waitForTimeout(300);

// 3. 生成 All Time Buy 计划弹窗（勾选演示配件）
await go('fc-buyout');
i = await findRow(DEMO);
console.log('BUYOUT_ROW', i, (await p.locator('.ant-table-tbody tr.ant-table-row').nth(i).innerText()).replace(/\s+/g, ' ').slice(0, 200));
await p.locator('.ant-table-tbody tr.ant-table-row').nth(i).locator('input[type=checkbox]').first().check().catch(() => {});
await p.waitForTimeout(300);
await p.locator('button', { hasText: /生成\s*All\s*time\s*buy\s*计划/i }).first().click();
await p.waitForTimeout(900);
modal = p.locator('.ant-modal-wrap:not([style*="display: none"]) .ant-modal-content').last();
await p.evaluate(() => { const ws = document.querySelectorAll('.ant-modal-wrap:not([style*="display: none"]) .ant-modal'); ws.forEach(el => { el.style.width = '1900px'; el.style.maxWidth = '95vw'; }); });
await p.waitForTimeout(500);
const genTxt = (await modal.innerText()).replace(/\s+/g, ' ');
console.log('ATB_GEN', genTxt.slice(0, 480));
console.log('ATB_GEN_HAS_2020', genTxt.includes('2020'), 'HAS_2026~2029', genTxt.includes('2026~2029'), 'HAS_2035', genTxt.includes('2035'));
await modal.screenshot({ path: OUT + 'eop9b_atb_gen_full_20261212.png' });
await b.close();
console.log('SHOTS_DONE');
