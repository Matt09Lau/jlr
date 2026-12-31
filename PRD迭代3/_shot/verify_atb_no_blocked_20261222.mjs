import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H='/Users/apple/Documents/数策/捷豹路虎/jlr/前端设计稿/JLR_主数据前端设计稿.html';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:2200,height:900},deviceScaleFactor:2});
p.on('pageerror',e=>console.log('PAGEERROR:',e.message));
await p.addInitScript(()=>{try{sessionStorage.setItem('jlrs_sso_authed','1')}catch(e){}});
await p.goto(pathToFileURL(H).href+'#all-time-buy-report',{waitUntil:'load'});
await p.reload({waitUntil:'load'});
await p.waitForTimeout(1800);
const r=await p.evaluate(()=>{
  const pane=document.querySelector('.ant-tabs-tabpane-active');
  const ths=[...pane.querySelectorAll('thead th')].map(t=>t.innerText.replace(/\s+/g,' ').trim());
  return {cols:ths.length, blocked: ths.filter(t=>t.includes('Blocked')||t.includes('中外运')), head:ths.slice(0,12)};
});
console.log(JSON.stringify(r,null,1));
console.log('SUMMARY_TAB_LABEL:', await p.locator('.ant-tabs-tab', {hasText:'批次汇总'}).count());
await p.screenshot({path:'/Users/apple/Documents/数策/捷豹路虎/output/atb-noblocked-20261222.png'});
await b.close();
