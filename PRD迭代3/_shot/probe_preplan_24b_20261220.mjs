import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H = 'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html';
const OUT = 'D:/数策/捷豹路虎项目/PRD迭代3/_shot/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] });
const errs = [];

async function newPage(hash) {
  const ctx = await b.newContext({ viewport: { width: 2200, height: 1150 }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  p.setDefaultTimeout(12000);
  p.on('pageerror', e => { errs.push(e.message); console.log('PAGEERROR:', e.message); });
  p.on('console', m => { if (m.type() === 'error') { errs.push(m.text()); console.log('CONSOLE_ERROR:', m.text().slice(0, 300)); } });
  await p.addInitScript(() => { try { sessionStorage.setItem('jlrs_sso_authed', '1'); } catch (e) {} });
  await p.goto(pathToFileURL(H).href + '#' + hash, { waitUntil: 'load' });
  await p.reload({ waitUntil: 'load' });
  await p.waitForTimeout(2200);
  return p;
}

// ===== A. 预计划列表（全新数据：12 条样例，含登记日期/计算策略兜底） =====
{
  const p = await newPage('po-preplan');
  const rows = p.locator('.ant-table-tbody tr.ant-table-row');
  console.log('A_PREPLAN_ROWS', await rows.count());
  for (let i = 0; i < Math.min(await rows.count(), 3); i++) {
    const t = (await rows.nth(i).locator('td').allInnerTexts()).map(s => s.trim());
    console.log('  A_ROW', i, 'code', t[2], 'calc=', t[t.length - 4], 'reg=', JSON.stringify(t.slice(-3)));
  }
  // 采购组织筛选 JLRC
  const sel = p.locator('.filter-items .f-item', { hasText: '采购组织' }).locator('.ant-select').first();
  console.log('A_HAS_PREPLAN_PURCH_FILTER', await sel.count());
  const before = await p.locator('.pager-row .total, .pager-row').first().innerText().catch(() => '');
  await sel.click({ force: true });
  await p.waitForTimeout(400);
  await p.locator('.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option', { hasText: 'JLRC' }).first().click({ force: true });
  await p.waitForTimeout(250);
  await p.locator('.filter-actions button').filter({ hasText: /搜\s*索/ }).click({ force: true });
  await p.waitForTimeout(700);
  console.log('A_PAGER_BEFORE', before.replace(/\s+/g, ' ').slice(0, 60), 'AFTER_JLRC', await rows.count(), 'TOTAL_TXT', (await p.locator('.pager-row').first().innerText()).replace(/\s+/g, ' ').slice(0, 60));
  await p.screenshot({ path: OUT + 'preplan_24_preplan_filtered_20261220.png', fullPage: false });
  await p.locator('.filter-actions button').filter({ hasText: /重\s*置/ }).click({ force: true });
  await p.waitForTimeout(600);
  console.log('A_AFTER_RESET_ROWS', await rows.count());
  // 登记弹窗
  const regBtn = p.locator('.ant-table-tbody tr.ant-table-row .link-btn', { hasText: '登记' }).first();
  await regBtn.click({ force: true });
  await p.waitForTimeout(600);
  const rm = p.locator('.ant-modal-content').filter({ hasText: '登记 · 预计划' }).first();
  console.log('A_REG_MODAL', (await rm.innerText()).replace(/\s+/g, ' ').slice(0, 150));
  const inp = rm.locator('input[maxlength="20"], .ant-input').first();
  console.log('A_REG_REASON_MAXLEN_ATTR', await rm.locator('.ant-input').last().getAttribute('maxlength'));
  await p.screenshot({ path: OUT + 'preplan_24_reg_modal_20261220.png', fullPage: false });
  await p.locator('.ant-modal-content button', { hasText: '取 消' }).last().click({ force: true });
  await p.waitForTimeout(300);
  // 计算详情（第一条有兜底说明的）
  const detailBtns = p.locator('.ant-table-tbody tr.ant-table-row .link-btn', { hasText: '详情' });
  let opened = false;
  for (let i = 0; i < Math.min(await rows.count(), 12); i++) {
    await detailBtns.nth(i).click({ force: true });
    await p.waitForTimeout(500);
    const dm = p.locator('.ant-modal-content').filter({ hasText: '计算详情' }).first();
    const txt = (await dm.innerText()).replace(/\s+/g, ' ');
    if (txt.includes('兜底说明')) {
      console.log('A_DETAIL_ROW', i, 'HAS_FALLBACK_NOTE', txt.match(/兜底说明[^]{0,60}/)?.[0]);
      await p.screenshot({ path: OUT + 'preplan_24_detail_20261220.png', fullPage: false });
      opened = true;
      await dm.locator('button', { hasText: '关 闭' }).click({ force: true });
      break;
    }
    await dm.locator('button', { hasText: '关 闭' }).click({ force: true });
    await p.waitForTimeout(250);
  }
  console.log('A_DETAIL_FOUND', opened);
  await p.context().close();
}

// ===== B. 长周期：整页 + 无数据置灰 + 勾选范围弹窗 =====
{
  const p = await newPage('fc-long');
  const rows = p.locator('.ant-table-tbody tr.ant-table-row');
  await p.screenshot({ path: OUT + 'preplan_24_fclong_page_20261220.png', fullPage: false });
  // 未勾选：打开批量圆整弹窗（仅裁剪弹窗）
  const bb0 = p.locator('.toolbar-row button').filter({ hasText: /批量圆整/ }).first();
  await bb0.click({ force: true });
  await p.waitForTimeout(600);
  const m0 = p.locator('.ant-modal-content').filter({ hasText: '稀疏件圆整策略' }).first();
  console.log('B_MODAL_NOSEL', (await m0.innerText()).replace(/\s+/g, ' ').slice(0, 120));
  const mb0 = await m0.boundingBox();
  await p.screenshot({ path: OUT + 'preplan_24_batch_unselected_20261220.png', clip: { x: Math.max(0, mb0.x - 20), y: Math.max(0, mb0.y - 20), width: mb0.width + 40, height: mb0.height + 40 } });
  await m0.locator('button', { hasText: '取 消' }).click({ force: true });
  await p.waitForTimeout(300);
  // 勾选 2 行后打开批量圆整
  const cbs = p.locator('.ant-table-tbody tr.ant-table-row .ant-checkbox-input');
  await cbs.nth(0).check({ force: true });
  await cbs.nth(1).check({ force: true });
  await p.waitForTimeout(300);
  const bb = p.locator('.toolbar-row button').filter({ hasText: /批量圆整/ }).first();
  console.log('B_SEL_BTN', (await bb.innerText()).trim());
  await bb.click({ force: true });
  await p.waitForTimeout(600);
  const m = p.locator('.ant-modal-content').filter({ hasText: '稀疏件圆整策略' }).first();
  console.log('B_MODAL_SEL', (await m.innerText()).replace(/\s+/g, ' ').slice(0, 140));
  const mb = await m.boundingBox();
  await p.screenshot({ path: OUT + 'preplan_24_batch_selected_20261220.png', clip: { x: Math.max(0, mb.x - 20), y: Math.max(0, mb.y - 20), width: mb.width + 40, height: mb.height + 40 } });
  await m.locator('button', { hasText: '取 消' }).click({ force: true });
  await p.waitForTimeout(300);
  // 取消勾选后：无数据过滤 → 按钮置灰并提示
  await cbs.nth(0).uncheck({ force: true });
  await cbs.nth(1).uncheck({ force: true });
  await p.waitForTimeout(300);
  const codeInput = p.locator('.filter-items input[placeholder="配件名称"]').first();
  await codeInput.fill('ZZZZ-NO-DATA');
  await p.locator('.filter-actions button').filter({ hasText: /搜\s*索/ }).click({ force: true });
  await p.waitForTimeout(700);
  console.log('B_NODATA_ROWS', await rows.count(), 'BTN_DISABLED', await bb.isDisabled());
  await bb.hover({ force: true }).catch(() => {});
  await p.waitForTimeout(700);
  const tip = await p.locator('.ant-tooltip-inner').first().innerText().catch(() => '');
  console.log('B_TOOLTIP', tip);
  await p.screenshot({ path: OUT + 'preplan_24_batch_nodata_20261220.png', fullPage: false });
  await p.context().close();
}

console.log('ERRORS', errs.length, errs.slice(0, 5));
await b.close();
console.log('PROBE2_DONE');
