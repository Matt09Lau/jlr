import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 } });
p.setDefaultTimeout(30000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });

async function scan(tag, hash, shotName, mode) {
  await p.goto(pathToFileURL(H).href + '#' + hash, { waitUntil: 'load' });
  await p.reload({ waitUntil: 'load' });
  await p.waitForTimeout(1500);
  if (mode === 'eop') {
    await p.getByText('按EOP年份', { exact: true }).first().click({ force: true });
    await p.waitForTimeout(500);
  }
  const rows = p.locator('.ant-table-tbody tr.ant-table-row');
  const n = await rows.count();
  let found = 0;
  for (let i = 0; i < Math.min(n, 15); i++) {
    const r = rows.nth(i);
    const link = r.getByText('详情', { exact: true }).first();
    if (!await link.count()) continue;
    await link.click({ force: true });
    await p.waitForTimeout(400);
    const modal = p.locator('.ant-modal-content:visible').last();
    const labels = await modal.locator('.ant-table-tbody tr.ant-table-row td:first-child').allInnerTexts();
    if (!labels.some(s => s.includes('调整后预测值'))) {
      await p.locator('.ant-modal-close').last().click({ force: true }).catch(() => {});
      continue;
    }
    const trs = modal.locator('.ant-table-tbody tr.ant-table-row');
    const lines = [];
    for (let j = 0; j < await trs.count(); j++) {
      const cells = (await trs.nth(j).locator('td').allInnerTexts()).map(s => s.trim());
      lines.push(cells.join('|'));
    }
    const alert = await modal.locator('.ant-alert').count();
    const isSparse = alert > 0;
    if (isSparse) {
      found++;
      console.log(tag, 'SPARSE', (await modal.locator('.ant-modal-title').innerText()).trim(), 'ALERT=', (await modal.locator('.ant-alert').innerText()).trim());
      lines.forEach(l => console.log(tag, '  ', l));
      const orig = lines.find(l => l.startsWith('原始预测值|')) || '';
      const adj = lines.find(l => l.startsWith('调整后预测值|')) || '';
      const origVals = orig.split('|').slice(1, -1).map(Number);
      const adjVals = adj.split('|').slice(1, -1).map(Number);
      const hasDec = origVals.some(v => !Number.isInteger(v));
      const allInt = adjVals.length > 0 && adjVals.every(v => Number.isInteger(v));
      console.log(tag, 'CHECK', 'origHasDecimal=' + hasDec, 'adjustedAllInteger=' + allInt, 'origSum=' + origVals.reduce((a, b) => a + b, 0), 'adjSum=' + adjVals.reduce((a, b) => a + b, 0));
      if (found === 1) await modal.screenshot({ path: OUT + shotName });
      if (found >= 1) break;
    }
    await p.locator('.ant-modal-close').last().click({ force: true }).catch(() => {});
    await p.waitForTimeout(200);
  }
  if (!found) console.log(tag, 'NO_SPARSE_FOUND');
}

await scan('preplan10y', 'po-preplan', 'sparse_dec_preplan_detail_20261222.png', '10y');
await scan('preplaneop', 'po-preplan', 'sparse_dec_preplan_eop_detail_20261222.png', 'eop');
await scan('atb', 'po-atb', 'sparse_dec_atb_detail_20261222.png', '');
await b.close();
