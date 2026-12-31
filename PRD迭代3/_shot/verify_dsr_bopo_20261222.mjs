import { chromium } from 'playwright-core';
import { pathToFileURL } from 'url';
const H='/Users/apple/Documents/数策/捷豹路虎/jlr/前端设计稿/JLR_主数据前端设计稿.html';
const OUT='/Users/apple/Documents/数策/捷豹路虎/output/';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:2200,height:900},deviceScaleFactor:2});
p.on('pageerror',e=>console.log('PAGEERROR:',e.message));
await p.addInitScript(()=>{try{sessionStorage.setItem('jlrs_sso_authed','1')}catch(e){}});
await p.goto(pathToFileURL(H).href+'#domestic-supply-report',{waitUntil:'load'});
await p.reload({waitUntil:'load'});
await p.waitForTimeout(1800);
const pane='.ant-tabs-tabpane-active ';
for(const g of ['base','stock','bo','po','exec']){
  console.log('TH_'+g.toUpperCase()+':', await p.locator(pane+'th.dsr-th-'+g).count(), 'TD:', await p.locator(pane+'td.dsr-c-'+g).count());
}
const info=await p.evaluate(()=>{
  const pane=document.querySelector('.ant-tabs-tabpane-active');
  const ths=[...pane.querySelectorAll('thead th')];
  const pick=t=>{const i=ths.findIndex(x=>x.innerText.replace(/\s+/g,' ').trim()===t); const th=ths[i]; const td=pane.querySelector('tbody tr.ant-table-row').children[i]; return th?{t,cls:th.className.replace(/\s+/g,' '),thBg:getComputedStyle(th).backgroundColor,thColor:getComputedStyle(th).color,tdBg:getComputedStyle(td).backgroundColor}:{t,missing:true};};
  return ['BO','最大BO Age','Total Lines','open po','延期大于90天open po'].map(pick);
});
console.log(JSON.stringify(info,null,1));
await p.screenshot({path:OUT+'dsr-bopo-detail-20261222.png'});
// scroll right to PO region & screenshot table
await p.evaluate(()=>{const el=document.querySelector('.ant-tabs-tabpane-active .ant-table-body')||document.querySelector('.ant-tabs-tabpane-active .ant-table-content'); if(el){el.scrollLeft=el.scrollWidth*0.55;}});
await p.waitForTimeout(400);
await p.locator('.ant-tabs-tabpane-active .ant-table').first().screenshot({path:OUT+'dsr-bopo-detail-mid-20261222.png'});
// summary tab
await p.locator('.ant-tabs-tab',{hasText:'汇总表'}).click();
await p.waitForTimeout(1200);
for(const g of ['base','bo','exec']){
  console.log('SUM_TH_'+g.toUpperCase()+':', await p.locator(pane+'th.dsr-th-'+g).count(), 'TD:', await p.locator(pane+'td.dsr-c-'+g).count());
}
console.log('SUM_RISK_LEFT:', await p.locator(pane+'th.dsr-th-risk').count());
await p.screenshot({path:OUT+'dsr-bopo-summary-20261222.png'});
await b.close();
