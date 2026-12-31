import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';

const H = '/Users/apple/Documents/数策/捷豹路虎/jlr/前端设计稿/JLR_主数据前端设计稿.html';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const OUT = '/Users/apple/Documents/数策/捷豹路虎/output/';

const b = await chromium.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 900 }, deviceScaleFactor: 2 });
p.setDefaultTimeout(20000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#domestic-supply-report', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);

const pane = '.ant-tabs-tabpane-active ';
const cnt = (sel) => p.locator(pane + sel).count();

console.log('PAGE_TITLE:', await p.locator('.svc-page-title').first().innerText().catch(() => ''));
// 明细表：表头分组类 + 单元格分组类
for (const g of ['base', 'stock', 'risk', 'exec']) {
  console.log(`DETAIL_TH_${g.toUpperCase()}:`, await cnt('th.dsr-th-' + g));
  console.log(`DETAIL_TD_${g.toUpperCase()}:`, await cnt('td.dsr-c-' + g));
}
console.log('DETAIL_HEAD_COLS:', await cnt('thead th'));
console.log('DETAIL_TD_TOTAL:', await cnt('tbody td'));
// 风险着色留存
console.log('DETAIL_RISK_RK:', await cnt('.dsr-rk'), 'LV:', await cnt('.dsr-lv'), 'NUM:', await cnt('.dsr-num'));
// 旧的按类型文字色/标签应已清零
console.log('DETAIL_LEFTOVER_FT_TAG:', await cnt('.dsr-ft'), await cnt('.dsr-tag'));
// 抽检表头/单元格计算后的背景色
const bg = await p.evaluate(() => {
  const pane = document.querySelector('.ant-tabs-tabpane-active');
  const ths = [...pane.querySelectorAll('thead th')];
  const pick = (title) => {
    const i = ths.findIndex(t => t.innerText.replace(/\s+/g, ' ').trim().startsWith(title));
    const td = pane.querySelector('tbody tr.ant-table-row').children[i];
    return { title, thCls: ths[i].className.replace(/\s+/g, ' '), thBg: getComputedStyle(ths[i]).backgroundColor, thColor: getComputedStyle(ths[i]).color, tdCls: td.className, tdBg: getComputedStyle(td).backgroundColor };
  };
  return ['数据日期', 'LT', 'BO', '关键缺货行数', 'Owner'].map(pick);
});
console.log('DETAIL_BG_SAMPLE:', JSON.stringify(bg));
await p.screenshot({ path: OUT + 'dsr-groupbg-detail-20261222.png', fullPage: false });

// 横向滚到右侧确认 risk/exec 分组
await p.evaluate(() => { const el = document.querySelector('.ant-tabs-tabpane-active .ant-table-body') || document.querySelector('.ant-tabs-tabpane-active .ant-table-content'); if (el) el.scrollLeft = el.scrollWidth; });
await p.waitForTimeout(400);
await p.locator('.ant-tabs-tabpane-active .ant-table').first().screenshot({ path: OUT + 'dsr-groupbg-detail-right-20261222.png' });

// 汇总表
await p.locator('.ant-tabs-tab', { hasText: '汇总表' }).click();
await p.waitForTimeout(700);
for (const g of ['base', 'stock', 'risk', 'exec']) {
  console.log(`SUMMARY_TH_${g.toUpperCase()}:`, await cnt('th.dsr-th-' + g));
  console.log(`SUMMARY_TD_${g.toUpperCase()}:`, await cnt('td.dsr-c-' + g));
}
console.log('SUMMARY_HEAD_COLS:', await cnt('thead th'));
console.log('SUMMARY_RISK_NUM:', await cnt('.dsr-num'));
await p.locator('.ant-tabs-tabpane-active .ant-table').first().screenshot({ path: OUT + 'dsr-groupbg-summary-20261222.png' });

await b.close();
console.log('VERIFY_DONE');
