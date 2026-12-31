import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/report/net_stock_alert_20261229.png';
const OUT_MODAL = 'D:/数策/捷豹路虎项目/PRD迭代3/report/net_stock_alert_trend_20261229.png';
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

const title = await p.locator('.svc-page-title').first().innerText();
console.log('PAGE_TITLE', title);
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length, 'FIRST', headers[0], 'LAST', headers[headers.length - 1]);
const annual = headers.filter(h => /^过去第\d+年需求$/.test(h));
console.log('ANNUAL', annual.length, annual.join(','));
console.log('OP_COL', headers.includes('操作'));
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const idxs = ['仓库', '配件号', '过去第1年需求', '过去第10年需求', '库存标签'].map(n => headers.indexOf(n));
for (let i = 0; i < await rows.count(); i++) {
  const tds = await rows.nth(i).locator('td').allInnerTexts();
  console.log('ROW', i + 1, idxs.map(k => (tds[k] || '').trim()).join(' | '));
}
console.log('FILTER_COUNT', await p.locator('.filter-items .f-item').count());
await p.screenshot({ path: OUT, fullPage: true });
console.log('SHOT', OUT);

// 点击首行「查看趋势图」
const btn = rows.first().locator('td').last().locator('.link-btn');
console.log('BTN', await btn.innerText());
await btn.click();
await p.waitForTimeout(900);
const modal = p.locator('.ant-modal-wrap:not([style*="display:none"]) .ant-modal-content');
console.log('MODAL_VISIBLE', await modal.isVisible());
console.log('MODAL_TITLE', (await modal.locator('.ant-modal-title').innerText()).trim());
console.log('DESC', (await modal.locator('.ant-descriptions').innerText()).replace(/\s+/g, ' ').trim());
console.log('CHART_CANVAS', await modal.locator('#naTrendChart canvas').count());
await p.screenshot({ path: OUT_MODAL, fullPage: false });
console.log('SHOT_MODAL', OUT_MODAL);
console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
