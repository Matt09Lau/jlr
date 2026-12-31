import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H='/Users/apple/Documents/数策/捷豹路虎/jlr/前端设计稿/JLR_主数据前端设计稿.html';
const OUT='/Users/apple/Documents/数策/捷豹路虎/output/';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:2200,height:950},deviceScaleFactor:1.5});
p.on('pageerror',e=>console.log('PAGEERROR:',e.message));
p.on('console',m=>{ if(m.type()==='error') console.log('CONSOLE_ERR:',m.text()); });
await p.addInitScript(()=>{try{sessionStorage.setItem('jlrs_sso_authed','1')}catch(e){}});
await p.goto(pathToFileURL(H).href+'#rpt-ext',{waitUntil:'load'});
await p.reload({waitUntil:'load'});
await p.waitForTimeout(1800);
const ths=await p.evaluate(()=>[...document.querySelectorAll('.ant-table thead th')].map(t=>t.innerText.replace(/\s+/g,' ').trim()));
console.log('COLS:', ths.length, JSON.stringify(ths));
const multiline=await p.locator('.ant-table tbody .fsv-follow-list').count();
console.log('MULTILINE_CELLS:', multiline, 'FIRST:', await p.locator('.ant-table tbody .fsv-follow-list').first().innerText());
await p.screenshot({path:OUT+'rptext-v2-list-20261223.png'});
// open edit on first row with follow records
const rowIdx = await p.evaluate(()=>{
  const trs=[...document.querySelectorAll('.ant-table tbody tr.ant-table-row')];
  for(let i=0;i<trs.length;i++){ if(trs[i].querySelector('.fsv-follow-list')) return i; }
  return 0;
});
const row = p.locator('.ant-table tbody tr.ant-table-row').nth(rowIdx);
await row.locator('.link-btn', {hasText:'编辑'}).click();
await p.waitForTimeout(700);
console.log('MODAL_VISIBLE:', await p.locator('.ant-modal-wrap:visible .ant-modal-title').innerText());
console.log('TITLE_TEXT:', await p.locator('.ant-modal-wrap:visible .ant-modal-title').innerText());
console.log('TIP:', await p.locator('.ant-modal-wrap:visible .fsv-follow-tip').innerText());
console.log('ROWS_BEFORE:', await p.locator('.ant-modal-wrap:visible .fsv-follow-row').count());
console.log('HAS_ADD_TIP:', await p.locator('.ant-modal-wrap:visible .fsv-follow-hint').innerText());
await p.locator('.ant-modal-wrap:visible').screenshot({path:OUT+'rptext-v2-modal-20261223.png'});
// test validation: click add with empty date/text
await p.locator('.ant-modal-wrap:visible button', {hasText:'追加跟进'}).click();
await p.waitForTimeout(400);
console.log('MSG_EMPTY_DATE:', await p.locator('.ant-message-notice').last().innerText().catch(()=>'(no msg)'));
// fill draft
await p.locator('.ant-modal-wrap:visible .fsv-follow-add .ant-picker input').click();
await p.locator('.ant-modal-wrap:visible .fsv-follow-add .ant-picker input').fill('2026-12-23');
await p.locator('.ant-modal-wrap:visible .fsv-follow-add input.ant-input').fill('已与供应商确认 12/26 到货，后续持续跟踪');
await p.waitForTimeout(200);
await p.locator('.ant-modal-wrap:visible button', {hasText:'追加跟进'}).click();
await p.waitForTimeout(600);
console.log('MSG_ADD:', await p.locator('.ant-message-notice').last().innerText().catch(()=>'(no msg)'));
console.log('ROWS_AFTER_ADD:', await p.locator('.ant-modal-wrap:visible .fsv-follow-row').count());
console.log('FIRST_ROW:', await p.locator('.ant-modal-wrap:visible .fsv-follow-row').first().innerText());
await p.locator('.ant-modal-wrap:visible').screenshot({path:OUT+'rptext-v2-modal-added-20261223.png'});
// duplicate date validation
await p.locator('.ant-modal-wrap:visible .fsv-follow-add .ant-picker input').click();
await p.locator('.ant-modal-wrap:visible .fsv-follow-add .ant-picker input').fill('2026-12-23');
await p.locator('.ant-modal-wrap:visible .fsv-follow-add input.ant-input').fill('重复日期测试');
await p.locator('.ant-modal-wrap:visible button', {hasText:'追加跟进'}).click();
await p.waitForTimeout(400);
console.log('MSG_DUP:', await p.locator('.ant-message-notice').last().innerText().catch(()=>'(no msg)'));
// save
await p.locator('.ant-modal-wrap:visible button', {hasText:'保 存'}).click().catch(async()=>{ await p.locator('.ant-modal-wrap:visible button.ant-btn-primary').last().click(); });
await p.waitForTimeout(900);
console.log('MODAL_CLOSED:', await p.locator('.ant-modal-wrap:visible').count()===0);
const cellTxt = await p.locator('.ant-table tbody tr.ant-table-row').nth(rowIdx).locator('.fsv-follow-list').innerText().catch(()=>'(none)');
console.log('CELL_AFTER_SAVE:', cellTxt.replace(/\n/g,' | '));
await b.close();
