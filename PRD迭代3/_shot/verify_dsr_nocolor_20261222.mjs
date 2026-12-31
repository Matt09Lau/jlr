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

console.log('PAGE_TITLE:', await p.locator('.svc-page-title').first().innerText().catch(() => ''));

// 明细表：图例数、行底色 class、单元格着色是否保留
console.log('DETAIL_LEGEND_COUNT:', await p.locator('.dsr-legend').count());
const dRows = p.locator('.ant-tabs-tabpane-active .ant-table-tbody tr.ant-table-row');
let dBg = 0;
for (let i = 0; i < await dRows.count(); i++) {
  const cls = (await dRows.nth(i).getAttribute('class')) || '';
  if (/rpt-row-(high|mid|low)/.test(cls)) dBg++;
}
console.log('DETAIL_ROWS_WITH_BGCLASS:', dBg);
console.log('DETAIL_CELL_DSR_RK:', await p.locator('.ant-tabs-tabpane-active .dsr-rk').count());
console.log('DETAIL_CELL_DSR_LV:', await p.locator('.ant-tabs-tabpane-active .dsr-lv').count());
console.log('DETAIL_CELL_DSR_NUM:', await p.locator('.ant-tabs-tabpane-active .dsr-num').count());
await p.screenshot({ path: OUT + 'dsr-nocolor-detail-20261222.png', fullPage: true });

// 汇总表
await p.locator('.ant-tabs-tab', { hasText: '汇总表' }).click();
await p.waitForTimeout(700);
console.log('SUMMARY_LEGEND_COUNT:', await p.locator('.dsr-legend:visible').count());
const sRows = p.locator('.ant-tabs-tabpane-active .ant-table-tbody tr.ant-table-row');
let sBg = 0;
for (let i = 0; i < await sRows.count(); i++) {
  const cls = (await sRows.nth(i).getAttribute('class')) || '';
  if (/rpt-row-(high|mid|low)/.test(cls)) sBg++;
}
console.log('SUMMARY_ROWS_WITH_BGCLASS:', sBg);
console.log('SUMMARY_CELL_DSR_NUM:', await p.locator('.ant-tabs-tabpane-active .dsr-num').count());
await p.screenshot({ path: OUT + 'dsr-nocolor-summary-20261222.png', fullPage: true });

await b.close();
console.log('VERIFY_DONE');
