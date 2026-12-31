import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H='/Users/apple/Documents/数策/捷豹路虎/jlr/前端设计稿/JLR_主数据前端设计稿.html';
const OUT='/Users/apple/Documents/数策/捷豹路虎/output/';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:2400,height:950},deviceScaleFactor:1.5});
p.on('pageerror',e=>console.log('PAGEERROR:',e.message));
await p.addInitScript(()=>{try{sessionStorage.setItem('jlrs_sso_authed','1')}catch(e){}});
await p.goto(pathToFileURL(H).href+'#domestic-supply-report',{waitUntil:'load'});
await p.reload({waitUntil:'load'});
await p.waitForTimeout(2000);
const pane='.ant-tabs-tabpane-active ';
console.log('DETAIL_COLS:', await p.locator(pane+'thead th').count());
for(const g of ['base','stock','bo','po','exec']) console.log('TH_'+g+':', await p.locator(pane+'th.dsr-th-'+g).count());
const heads=await p.evaluate(()=>[...document.querySelectorAll('.ant-tabs-tabpane-active thead th')].map(t=>t.innerText.replace(/\s+/g,' ').trim()));
console.log('HEADS:', heads.join(' | '));
console.log('FILTER_LABELS:', await p.evaluate(()=>[...document.querySelectorAll('.ant-tabs-tabpane-active .f-label')].map(e=>e.innerText)));
console.log('TITLE_MINI:', await p.evaluate(()=>[...document.querySelectorAll('.ant-tabs-tabpane-active .rpt-mini')].map(e=>e.innerText)));
await p.screenshot({path:OUT+'dsr-v2-detail-20261223.png'});
// scroll to right
await p.evaluate(()=>{const el=document.querySelector('.ant-tabs-tabpane-active .ant-table-body')||document.querySelector('.ant-tabs-tabpane-active .ant-table-content'); if(el) el.scrollLeft=el.scrollWidth;});
await p.waitForTimeout(400);
await p.locator('.ant-tabs-tabpane-active .ant-table').first().screenshot({path:OUT+'dsr-v2-detail-right-20261223.png'});
// summary
await p.locator('.ant-tabs-tab',{hasText:'汇总表'}).click();
await p.waitForTimeout(1500);
console.log('SUM_COLS:', await p.locator(pane+'thead th').count());
console.log('SUM_ROWS:', await p.locator(pane+'tbody tr.ant-table-row').count());
console.log('SUM_TOTAL_ROW:', await p.locator(pane+'tbody tr.dsr-sum-row').count());
const sumInfo=await p.evaluate(()=>{
  const pane=document.querySelector('.ant-tabs-tabpane-active');
  const rows=[...pane.querySelectorAll('tbody tr')].map(tr=>[...tr.querySelectorAll('td')].map(td=>td.innerText.trim()));
  return {last:rows[rows.length-1], first:rows[0]};
});
console.log(JSON.stringify(sumInfo,null,1));
await p.screenshot({path:OUT+'dsr-v2-summary-20261223.png'});
await b.close();
