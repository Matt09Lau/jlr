import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';

const H = '/Users/apple/Documents/数策/捷豹路虎/jlr/前端设计稿/JLR_主数据前端设计稿.html';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const OUT = '/Users/apple/Documents/数策/捷豹路虎/output/';

const b = await chromium.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1300 }, deviceScaleFactor: 2 });
p.setDefaultTimeout(20000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#domestic-supply-report', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);

// 确认进入国产供应件报表
const title = await p.locator('.svc-page-title').first().innerText().catch(() => '');
console.log('PAGE_TITLE:', title);

// 图例数量
const legends = await p.locator('.dsr-legend').count();
console.log('DETAIL_LEGEND_COUNT(active detail):', legends);

// 明细表行底色分级统计（当前 active=detail）
const detailRows = p.locator('.ant-tabs-tabpane-active .ant-table-tbody tr.ant-table-row');
const dn = await detailRows.count();
const rowClassStat = {};
for (let i = 0; i < dn; i++) {
  const cls = await detailRows.nth(i).getAttribute('class');
  const key = (cls.match(/rpt-row-(high|mid|low)/) || ['none'])[0];
  rowClassStat[key] = (rowClassStat[key] || 0) + 1;
}
console.log('DETAIL_ROWS:', dn, 'ROW_CLASS_STAT:', JSON.stringify(rowClassStat));

// 关键缺货行数单元格 class 分布
const rkStat = {};
const rkNodes = await p.locator('.ant-tabs-tabpane-active .dsr-rk').all();
for (const n of rkNodes) {
  const c = await n.getAttribute('class');
  const lv = (c.match(/dsr-rk (\w+)/) || [])[1] || '?';
  rkStat[lv] = (rkStat[lv] || 0) + 1;
}
console.log('KEYLINE_CLASS_STAT:', JSON.stringify(rkStat));

// 库存水平标签分布
const lvStat = {};
const lvNodes = await p.locator('.ant-tabs-tabpane-active .dsr-lv').all();
for (const n of lvNodes) {
  const c = await n.getAttribute('class');
  const lv = (c.match(/dsr-lv (\w+)/) || [])[1] || '?';
  lvStat[lv] = (lvStat[lv] || 0) + 1;
}
console.log('LEVEL_CLASS_STAT:', JSON.stringify(lvStat));

// 数值着色数量（BO Age / 延期PO）
const numCls = await p.locator('.ant-tabs-tabpane-active .dsr-num').all();
console.log('DETAIL_NUM_COLORED_CELLS:', numCls.length);

// 截图：明细表
await p.evaluate(() => { document.querySelectorAll('.ant-table-content, .ant-table-body').forEach(el => { el.scrollLeft = 0; }); });
await p.waitForTimeout(300);
await p.screenshot({ path: OUT + 'dsr-color-detail-20261222.png', fullPage: true });

// 切到汇总表
await p.locator('.ant-tabs-tab', { hasText: '汇总表' }).click();
await p.waitForTimeout(700);
const sumLegends = await p.locator('.dsr-legend:visible').count();
console.log('SUMMARY_LEGEND_COUNT:', sumLegends);
const sumRows = p.locator('.ant-tabs-tabpane-active .ant-table-tbody tr.ant-table-row');
const sn = await sumRows.count();
const sumRowStat = {};
for (let i = 0; i < sn; i++) {
  const cls = await sumRows.nth(i).getAttribute('class');
  const key = (cls.match(/rpt-row-(high|mid|low)/) || ['none'])[0];
  sumRowStat[key] = (sumRowStat[key] || 0) + 1;
}
console.log('SUMMARY_ROWS:', sn, 'ROW_CLASS_STAT:', JSON.stringify(sumRowStat));
const sumNum = await p.locator('.ant-tabs-tabpane-active .dsr-num').all();
console.log('SUMMARY_NUM_COLORED_CELLS:', sumNum.length);
await p.screenshot({ path: OUT + 'dsr-color-summary-20261222.png', fullPage: true });

await b.close();
console.log('VERIFY_DONE');
