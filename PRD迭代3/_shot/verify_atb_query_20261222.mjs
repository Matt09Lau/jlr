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
await p.goto(pathToFileURL(H).href + '#all-time-buy-report', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(1800);

const pane = '.ant-tabs-tabpane-active ';
console.log('PAGE_TITLE:', await p.locator('.svc-page-title').first().innerText().catch(() => ''));
console.log('DETAIL_QUERY_BTN:', await p.locator(pane + '.filter-actions button', { hasText: /查\s*询/ }).count());
console.log('DETAIL_RESET_BTN:', await p.locator(pane + '.filter-actions button', { hasText: /重\s*置/ }).count());
console.log('DETAIL_EXPORT_BTN:', await p.locator('.toolbar-row button', { hasText: '导出' }).count());

const qBtn = p.locator(pane + '.filter-actions button', { hasText: /查\s*询/ }).first();
await qBtn.click();
await p.waitForTimeout(600);
const msg1 = await p.locator('.ant-message-notice-content').last().innerText().catch(() => '');
console.log('DETAIL_QUERY_MSG:', msg1);
await p.screenshot({ path: OUT + 'atb-query-detail-20261222.png' });

// 切换到批次汇总
await p.locator('.ant-tabs-tab', { hasText: '批次汇总' }).click();
await p.waitForTimeout(1200);
console.log('SUMMARY_QUERY_BTN:', await p.locator(pane + '.filter-actions button', { hasText: /查\s*询/ }).count());
console.log('SUMMARY_RESET_BTN:', await p.locator(pane + '.filter-actions button', { hasText: /重\s*置/ }).count());
await p.locator(pane + '.filter-actions button', { hasText: /查\s*询/ }).first().click();
await p.waitForTimeout(600);
const msg2 = await p.locator('.ant-message-notice-content').last().innerText().catch(() => '');
console.log('SUMMARY_QUERY_MSG:', msg2);
await p.screenshot({ path: OUT + 'atb-query-summary-20261222.png' });

await b.close();
