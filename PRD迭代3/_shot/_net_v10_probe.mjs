import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/report/net_stock_alert_20261229_v3.png';
const OUT_MODAL = 'D:/数策/捷豹路虎项目/PRD迭代3/report/net_stock_alert_trend_20261229_v3.png';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(20000);
const errs = [];
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#net-stock-alert', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2200);

const tabs = (await p.locator('.ant-tabs-tab').allInnerTexts()).map(s => s.trim());
console.log('TABS', tabs.join('|'));
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, 'FIRST', headers[0], 'LAST', headers[headers.length - 1]);
console.log('KEY_COLS', ['仓网','替代时间','替代是否超过一年','替代链条展示','建议行动','过去第1年需求','过去第10年需求'].map(h => h + '=' + headers.indexOf(h)).join(' '));
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('CJLR_ROWS', await rows.count());
const iPart = headers.indexOf('配件号');
const iNet = headers.indexOf('仓网');
for (let t = 0; t < tabs.length; t++) {
  await p.locator('.ant-tabs-tab').nth(t).click();
  await p.waitForTimeout(300);
  const parts = [];
  for (let i = 0; i < await rows.count(); i++) {
    const tds = await rows.nth(i).locator('td').allInnerTexts();
    parts.push((tds[iPart] || '').trim() + '/' + (tds[iNet] || '').trim());
  }
  console.log('TAB', tabs[t], parts.join(','));
}
await p.locator('.ant-tabs-tab').first().click();
await p.waitForTimeout(300);
await p.screenshot({ path: OUT, fullPage: true });
console.log('SHOT', OUT);

const btn = rows.first().locator('td').last().locator('.link-btn');
await btn.click();
await p.waitForTimeout(900);
const modal = p.locator('.ant-modal-wrap:not([style*="display:none"]) .ant-modal-content');
console.log('MODAL', await modal.isVisible(), 'CHART_CANVAS', await modal.locator('#naTrendChart canvas').count());
await p.screenshot({ path: OUT_MODAL, fullPage: false });
console.log('SHOT_MODAL', OUT_MODAL);
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
