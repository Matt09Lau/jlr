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

const title = await p.locator('.svc-page-title').first().innerText().catch(() => '');
console.log('PAGE_TITLE:', title);

// 定位国产供应件报表所在 template 内的 toolbar-row
const toolbar = p.locator('.toolbar-row', { has: p.locator('.svc-page-title', { hasText: '国产供应件报表' }) }).first();
const topExport = toolbar.locator('button.ant-btn-primary', { hasText: '导出' });
console.log('TOP_EXPORT_BTN_COUNT:', await topExport.count());
console.log('TOP_EXPORT_BTN_TEXT:', (await topExport.first().innerText()).trim());
// 顶部按钮是否在靠右容器
console.log('TOP_HAS_AUTO_MARGIN:', await toolbar.locator('div[style*="margin-left:auto"] .ant-btn-primary').count());

// 两页签内是否还有「导出明细 / 导出汇总」小按钮
console.log('OLD_EXPORT_DETAIL_LEFT:', await p.locator('button', { hasText: '导出明细' }).count());
console.log('OLD_EXPORT_SUMMARY_LEFT:', await p.locator('button', { hasText: '导出汇总' }).count());

// 点击顶部导出（当前=明细表页签），捕获 message
await p.evaluate(() => { window.__msgs = []; });
await topExport.first().click();
await p.waitForTimeout(400);
const m1 = (await p.locator('.ant-message').allInnerTexts()).join(' ').replace(/\s+/g, ' ').trim();
console.log('DETAIL_EXPORT_MSG:', m1);

// 切到汇总表页签，再点顶部导出
await p.locator('.ant-tabs-tab', { hasText: '汇总表' }).click();
await p.waitForTimeout(700);
await topExport.first().click();
await p.waitForTimeout(400);
const m2 = (await p.locator('.ant-message').allInnerTexts()).join(' ').replace(/\s+/g, ' ').trim();
console.log('SUMMARY_EXPORT_MSG:', m2);

await p.screenshot({ path: OUT + 'dsr-export-summary-20261222.png', fullPage: true });
await b.close();
console.log('VERIFY_DONE');
