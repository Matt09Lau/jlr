import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
p.setDefaultTimeout(12000);
const errs = [];
p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
await p.goto(pathToFileURL(H).href + '#stock-alert', { waitUntil: 'load' });
await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(2000);

const labels = (await p.locator('.filter-items .f-label').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('FILTER_ITEMS', labels.length, JSON.stringify(labels));
const headers = (await p.locator('.ant-table-thead th').allInnerTexts()).map(s => s.replace(/\s+/g, ''));
console.log('COL_COUNT', headers.length);
console.log('HEADERS', JSON.stringify(headers));
for (const kw of ['仓库', '过去1年加权月均销量', '最新配件的过去1年加权月均销量', '过去3个月月均销量', '过去6个月月均销量',
  '过去12个月月均销量', '最新件目标库存', '最新件订购点', '最新件最高风控线', '最新件最低风控线',
  '是否呆滞', '呆滞数量', '是否过剩', '过剩数量', '标签说明', '未来第12周预测']) {
  console.log('HAS', kw, headers.includes(kw), 'idx', headers.indexOf(kw));
}
console.log('NO 到货', !headers.some(h => h.includes('到货') && !h.includes('预计')), 'NO 周库存', !headers.some(h => h.includes('周库存')),
  'NO 旧字段', !headers.some(h => ['pipeline_bo_forecast_date', 'bo_forecast_date', '预测数量（未来4周）', '兜底值', '订购点', '最高风控线', '最低风控线'].includes(h)));
const rows = p.locator('.ant-table-tbody tr.ant-table-row');
console.log('ROW_COUNT', await rows.count());
const row0 = (await rows.nth(0).locator('td').allInnerTexts()).map(s => s.trim());
console.log('ROW0 fields', JSON.stringify({
  wh: row0[headers.indexOf('仓库')],
  code: row0[headers.indexOf('配件号')],
  avg3: row0[headers.indexOf('过去3个月月均销量')],
  weighted: row0[headers.indexOf('过去1年加权月均销量')],
  latestW: row0[headers.indexOf('最新配件的过去1年加权月均销量')],
  expMonths: row0[headers.indexOf('预期库存月数')],
  dullQty: row0[headers.indexOf('呆滞数量')],
  excessQty: row0[headers.indexOf('过剩数量')],
  tag: row0[headers.indexOf('库存标签')],
  tagNote: row0[headers.indexOf('标签说明')],
  w12: row0[headers.indexOf('未来第12周预测')]
}));
const allRows = await Promise.all((await rows.all()).map(async tr => {
  const tds = (await tr.locator('td').allInnerTexts()).map(s => s.trim());
  return { code: tds[headers.indexOf('配件号')], expM: tds[headers.indexOf('预期库存月数')],
    expD: tds[headers.indexOf('预期库存天数')], availM: tds[headers.indexOf('可用月数')],
    availD: tds[headers.indexOf('可用天数')], tag: tds[headers.indexOf('库存标签')],
    tagNote: tds[headers.indexOf('标签说明')] };
}));
const zeroSales = allRows.filter(r => r.expM === '-1');
console.log('MINUS1_ROWS', zeroSales.length, JSON.stringify(zeroSales));
console.log('TAGNOTE_VALUES', JSON.stringify([...new Set(allRows.map(r => r.tagNote))]));
await p.screenshot({ path: OUT + 'stock_alert_review_20261222.png', fullPage: true });

// 筛选项测试（是否过剩 = 是）
try {
  const item = p.locator('.filter-items .f-item', { hasText: '是否过剩' });
  console.log('EXCESS_ITEM', await item.count());
  await item.locator('.ant-select').click({ force: true });
  await p.waitForTimeout(350);
  await p.locator('.ant-select-item-option', { hasText: /^是$/ }).first().click({ force: true });
  await p.locator('.filter-actions .ant-btn').first().click({ force: true });
  await p.waitForTimeout(500);
  console.log('FILTERED_ROWS isExcess=是:', await p.locator('.ant-table-tbody tr.ant-table-row').count());
  await p.locator('.filter-actions .ant-btn').nth(1).click({ force: true });
  await p.waitForTimeout(400);
  console.log('RESET_ROWS', await p.locator('.ant-table-tbody tr.ant-table-row').count());
} catch (e) { console.log('FILTER_ERR', e.message.slice(0, 200)); }

// 标签说明筛选项测试
try {
  const item2 = p.locator('.filter-items .f-item', { hasText: '标签说明' });
  console.log('TAGNOTE_ITEM', await item2.count());
  await item2.locator('.ant-select').click({ force: true });
  await p.waitForTimeout(350);
  const opts = await p.locator('.ant-select-item-option').allInnerTexts();
  console.log('TAGNOTE_OPTIONS', opts.length, JSON.stringify(opts));
  await p.locator('.ant-select-item-option', { hasText: /^被替代,过去36个月无需求$/ }).first().click({ force: true });
  await p.locator('.filter-actions .ant-btn').first().click({ force: true });
  await p.waitForTimeout(500);
  console.log('FILTERED_ROWS tagNote=被替代,过去36个月无需求:', await p.locator('.ant-table-tbody tr.ant-table-row').count());
  await p.locator('.filter-actions .ant-btn').nth(1).click({ force: true });
  await p.waitForTimeout(400);
} catch (e) { console.log('TAGNOTE_ERR', e.message.slice(0, 200)); }

console.log('ERRORS', errs.length);
await b.close();
console.log('PROBE_DONE');
