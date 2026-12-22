import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 2200, height: 1100 } });
p.setDefaultTimeout(30000);
p.on('pageerror', e => console.log('PAGEERROR:', e.message));
await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });

for (const [hash, tag] of [['po-preplan', 'preplan'], ['po-atb', 'atb']]) {
  await p.goto(pathToFileURL(H).href + '#' + hash, { waitUntil: 'load' });
  await p.reload({ waitUntil: 'load' });
  await p.waitForTimeout(1500);
  await p.evaluate(() => { document.querySelectorAll('.ant-alert').forEach(el => { el.style.display = 'none'; }); });
  // 找前几行里「详情」按钮，优先选择数值非全 0 的行
  const rows = p.locator('.ant-table-tbody tr.ant-table-row');
  const n = await rows.count();
  let clicked = false;
  for (let i = 0; i < Math.min(n, 12); i++) {
    const r = rows.nth(i);
    const txt = (await r.innerText()).replace(/\s+/g, '');
    const link = r.getByText('详情', { exact: true }).first();
    if (await link.count()) {
      await link.click({ force: true });
      await p.waitForTimeout(500);
      const modal = p.locator('.ant-modal-content:visible').last();
      const labels = await modal.locator('.ant-table-tbody tr.ant-table-row td:first-child').allInnerTexts();
      const first = await modal.locator('.ant-table-tbody tr.ant-table-row').first().locator('td').allInnerTexts();
      const second = await modal.locator('.ant-table-tbody tr.ant-table-row').nth(1).locator('td').allInnerTexts();
      if (labels.some(s => s.includes('调整后预测值'))) {
        console.log(tag, 'TITLE', (await modal.locator('.ant-modal-title').innerText()).trim());
        console.log(tag, 'LABELS', labels.map(s => s.trim()).join(' | '));
        console.log(tag, 'ORIG_ROW', first.map(s => s.trim()).join('|'));
        console.log(tag, 'ADJ_ROW', second.map(s => s.trim()).join('|'));
        const diff = first.slice(1).join('|') !== second.slice(1).join('|');
        console.log(tag, 'DIFF', diff);
        if (diff) {
          await modal.screenshot({ path: OUT + 'detail_orig_' + tag + '_20261222.png' });
          clicked = true;
          break;
        }
      }
      await p.locator('.ant-modal-close').last().click({ force: true }).catch(() => {});
      await p.waitForTimeout(250);
    }
  }
  if (!clicked) console.log(tag, 'NO_DETAIL_MODAL');
}
await b.close();
