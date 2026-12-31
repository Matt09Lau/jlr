import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H='/Users/apple/Documents/数策/捷豹路虎/jlr/前端设计稿/JLR_主数据前端设计稿.html';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:2000,height:950},deviceScaleFactor:1.5});
p.on('pageerror',e=>console.log('PAGEERROR:',e.message));
await p.addInitScript(()=>{try{sessionStorage.setItem('jlrs_sso_authed','1')}catch(e){}});
await p.goto(pathToFileURL(H).href+'#rpt-ext',{waitUntil:'load'});
await p.reload({waitUntil:'load'});
await p.waitForTimeout(1600);
// detail drawer
await p.locator('.ant-table tbody tr.ant-table-row').nth(1).locator('.link-btn', {hasText:'详情'}).click();
await p.waitForTimeout(700);
console.log('DRAWER_TITLE:', await p.locator('.ant-drawer-title').innerText());
console.log('DRAWER_FOLLOW:', (await p.locator('.ant-drawer .fsv-follow-list').first().innerText()).replace(/\n/g,' | '));
await p.locator('.ant-drawer-close').click().catch(()=>{});
await p.waitForTimeout(500);
// add modal
await p.locator('button', {hasText:'新增'}).click();
await p.waitForTimeout(600);
console.log('ADD_TITLE:', await p.locator('.ant-modal-wrap:visible .ant-modal-title').innerText());
console.log('ADD_ROWS:', await p.locator('.ant-modal-wrap:visible .fsv-follow-row').count());
console.log('ADD_EMPTY:', await p.locator('.ant-modal-wrap:visible .fsv-follow-empty').innerText());
// add a follow in new modal
await p.locator('.ant-modal-wrap:visible .fsv-follow-add .ant-picker input').click();
await p.waitForTimeout(300);
await p.locator('.ant-modal-wrap:visible .fsv-follow-add .ant-picker input').fill('2026-12-23');
await p.locator('.ant-modal-wrap:visible .fsv-follow-add .ant-picker input').press('Enter');
await p.locator('.ant-modal-wrap:visible .fsv-follow-add input.ant-input').fill('首次录入跟进');
await p.locator('.ant-modal-wrap:visible button', {hasText:'追加跟进'}).click();
await p.waitForTimeout(400);
console.log('ADD_ROWS_AFTER:', await p.locator('.ant-modal-wrap:visible .fsv-follow-row').count());
// save without code -> error
await p.locator('.ant-modal-wrap:visible button.ant-btn-primary', {hasText:/保\s*存/}).click();
await p.waitForTimeout(500);
console.log('SAVE_NO_CODE_MSG:', await p.locator('.ant-message-notice').last().innerText().catch(()=>'(no msg)'));
await b.close();
