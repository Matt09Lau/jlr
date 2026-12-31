import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/report/stock_alert_fc_prefix_20261230_v2.png';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(20000);
const errs = [];
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#stock-alert', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2200);

const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, 'FIRST', headers[0], 'LAST', headers[headers.length - 1]);
const i = name => headers.indexOf(name);
console.log('ORDER', ['最新替代件号','替代时间','替代是否超过一年','替代链条展示','车型'].map(n => n + ':' + i(n)).join(' '));
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROWS', await rows.count());
const iChain = i('替代链条展示');
console.log('CHAIN_NODES_ALL', await p.locator('.ant-table-tbody .chain-node').allInnerTexts());
let green = 0, dash = 0, off = 0;
for (let r = 0; r < await rows.count(); r++) {
  const c = rows.nth(r).locator('td').nth(iChain);
  green += await c.locator('line[stroke="#52c41a"]').count();
  dash += await c.locator('line[stroke-dasharray="3 2"]').count();
  off += await c.locator('.chain-node.off').count();
}
console.log('CHAINS', 'GREEN', green, 'DASH', dash, 'OFF_NODES', off);

// 筛选「替代是否超过一年」
const f = p.locator('.filter-bar, .filter-wrap, .f-item').first();
const sel = p.locator('.f-item').filter({ hasText: '替代是否超过一年' }).locator('.ant-select-selector');
await sel.click();
await p.waitForTimeout(250);
await p.locator('.ant-select-dropdown:visible .ant-select-item-option-content').filter({ hasText: '是' }).first().click();
await p.waitForTimeout(250);
console.log('FILTER_是', await rows.count());
await sel.click();
await p.waitForTimeout(250);
await p.locator('.ant-select-dropdown:visible .ant-select-item-option-content').filter({ hasText: '否' }).first().click();
await p.waitForTimeout(250);
console.log('FILTER_否', await rows.count());
await p.locator('.filter-actions .ant-btn').nth(1).click();
await p.waitForTimeout(250);
console.log('AFTER_RESET', await rows.count());

// 横向滚动到新增 3 列可见后截图
await p.evaluate(() => { const el = document.querySelector('.ant-table-body'); if (el) el.scrollLeft = 640; });
await p.waitForTimeout(350);
await p.screenshot({ path: OUT, fullPage: true });
console.log('SHOT', OUT);
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
