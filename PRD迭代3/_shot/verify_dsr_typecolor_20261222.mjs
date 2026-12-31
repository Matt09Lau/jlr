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

// 明细表：按字段类型着色的 class 统计
const count = async (sel) => p.locator('.ant-tabs-tabpane-active ' + sel).count();
console.log('DETAIL_FT_ALL:', await count('.dsr-ft'));
for (const t of ['ft-date', 'ft-code', 'ft-text', 'ft-num', 'ft-longtext', 'ft-empty']) {
  console.log('DETAIL_' + t.toUpperCase() + ':', await count('.dsr-ft.' + t));
}
console.log('DETAIL_TAG_ALL:', await count('.dsr-tag'));
for (const t of ['t-blue', 't-cyan', 't-purple', 't-green', 't-orange', 't-red', 't-magenta', 't-gray', 't-empty']) {
  console.log('DETAIL_TAG_' + t.toUpperCase() + ':', await count('.dsr-tag.' + t));
}
console.log('DETAIL_RISK_DSR_RK:', await count('.dsr-rk'));
console.log('DETAIL_RISK_DSR_LV:', await count('.dsr-lv'));
console.log('DETAIL_RISK_DSR_NUM:', await count('.dsr-num'));
// 列数校验：明细表头列数
console.log('DETAIL_HEAD_COLS:', await p.locator('.ant-tabs-tabpane-active thead th').count());
// 抽样检查首行某几列的实际渲染 class 与颜色
const sample = await p.evaluate(() => {
  const pane = document.querySelector('.ant-tabs-tabpane-active');
  const head = [...pane.querySelectorAll('thead th')].map(th => th.innerText.trim());
  const firstRow = pane.querySelector('tbody tr.ant-table-row');
  const tds = [...firstRow.querySelectorAll('td')];
  const picks = ['数据日期', '配件号', '配件名称', '配件类型', '是否最新配件', 'ABC分类', 'LT', '库存水平', 'Owner', '问题类型', '最新跟进措施'];
  return picks.map(name => {
    const i = head.indexOf(name);
    if (i < 0) return { name, missing: true };
    const el = tds[i].querySelector('.dsr-ft, .dsr-tag, .dsr-rk, .dsr-lv, .dsr-num') || tds[i];
    const span = tds[i].querySelector('span');
    return { name, text: (span ? span.innerText : tds[i].innerText).trim(), cls: span ? span.className : '', color: getComputedStyle(span || tds[i]).color };
  });
});
console.log('DETAIL_SAMPLE:', JSON.stringify(sample));
await p.screenshot({ path: OUT + 'dsr-type-color-detail-20261222.png', fullPage: true });

// 汇总表
await p.locator('.ant-tabs-tab', { hasText: '汇总表' }).click();
await p.waitForTimeout(700);
console.log('SUMMARY_FT_ALL:', await count('.dsr-ft'));
for (const t of ['ft-code', 'ft-text', 'ft-num', 'ft-longtext', 'ft-empty']) {
  console.log('SUMMARY_' + t.toUpperCase() + ':', await count('.dsr-ft.' + t));
}
console.log('SUMMARY_TAG_ALL:', await count('.dsr-tag'));
console.log('SUMMARY_RISK_DSR_NUM:', await count('.dsr-num'));
console.log('SUMMARY_HEAD_COLS:', await p.locator('.ant-tabs-tabpane-active thead th').count());
await p.screenshot({ path: OUT + 'dsr-type-color-summary-20261222.png', fullPage: true });

await b.close();
console.log('VERIFY_DONE');
