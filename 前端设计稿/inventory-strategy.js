/* 本地库存策略交互：数据仅保存在当前浏览器，不连接原系统。 */
(function(root){
'use strict';
const F=(key,label,type='text',options)=>({key,label,type,options});
const part=F('part','配件号','select',['LR000001','LR000002','LR000003','LR000004','LR000005','LR000006','LR000007','LR000008']);
const network=root.CSPPWarehouseNetwork||(typeof module!=='undefined'?require('./warehouse-network.js'):null);
const wh=F('wh','仓库编码','select',network.warehouses.map(w=>w.code));
const abc=F('abc','ABC分类','select',['A','B','C','D','E']);
const n=(k,l)=>F(k,l,'number'), sel=(k,l,o)=>F(k,l,'select',o);
const meta=[F('modifier','修改人名称'),F('updated','更新时间')];
const partCols=[part,F('partName','配件名称')], whCols=[wh,F('whName','仓库名称')];
const risk=[n('minCoef','最低风控线系数'),n('minDays','最低风控线调整天数'),n('maxCoef','最高风控线系数'),n('maxDays','最高风控线调整天数')];
/* 配件多分类风控线：四个分类维度选项独立定义，避免影响共用 abc 的其他页面。
   各类均含「空值」（真实数据值，代表该维度为空），不再提供「全部」通配选项。 */
const RR_ABC=['A','B','C','D','E','S0','S1','S2','S3','空值'];
const RR_XYZ=['X','Y','Z','空值'];
const RR_VOLUME=['特大件','大件','中件','中小件','小件','未知','空值'];
const RR_AMOUNT=['P25','P50','P75','P100','0','空值'];
/* 配件多分类风控线：四个分类维度必填、可多选；空数组视为未填（校验拦截）。
   唯一命中约束：同一建储类型＋仓库下，任意两条规则须至少在一个维度互斥，避免一条配件命中多条。 */
const RR_DIMS=['abc','xyz','volume','amount'];
const RR_LABELS={abc:'ABC分类',xyz:'XYZ分类',volume:'体积分类',amount:'金额分类'};
const rrm=(k,l,o)=>F(k,l,'multi',o);
function rrSet(v){
 if(v==null)return [];
 const arr=Array.isArray(v)?v:String(v).split(/[、,，;；]+/);
 const set=[...new Set(arr.map(x=>String(x).trim()).filter(Boolean))];
 return set.sort((a,b)=>a.localeCompare(b,'zh-CN'));
}
function rrIntersects(a,b){const A=rrSet(a),B=rrSet(b);if(!A.length||!B.length)return true;return A.some(x=>B.includes(x));}
function rrMatch(rule,part){if(String(rule.buildType??'')!==String(part.buildType??''))return false;if(String(rule.wh??'')!==String(part.wh??''))return false;return RR_DIMS.every(d=>{const s=rrSet(rule[d]);if(!s.length)return false;return s.includes(String(part[d]??''))||(s.includes('空值')&&(part[d]===''||part[d]==null));});}
function rrConflict(a,b){if(!a||!b)return false;if(a.id&&b.id&&a.id===b.id)return false;if(String(a.buildType??'')!==String(b.buildType??''))return false;if(String(a.wh??'')!==String(b.wh??''))return false;return RR_DIMS.every(d=>rrIntersects(a[d],b[d]));}
function rrText(v){const s=rrSet(v);return s.length?s.join('、'):'—';}
const types=['配件目标满足率','ABC分类目标满足率'];
const statusList=['待审批','待计划经理确认','待库存控制高级经理确认','审批通过','已驳回','已撤回'];
const resultLabels=['建储类型','建储版本','建储使用日期','配件号','配件名称','建储仓库编码','建储仓库名称','发货仓库编码','发货仓库名称','目标库存','最低风控线','最高风控线','风控后目标库存','风控后再订购点','兜底值','兜底后目标库存','兜底后再订购点','调整后目标库存','调整后再订购点','调整原因','周度预测','预测数据日期','周均销量','月度预测','月度预测日期','月均销量','需求波动','采购LT（天）','库间LT（天）','计划周期（天）','增储天数','增储生效日期','增储失效日期','目标满足率','服务水平','ABC分类','计划员','更新时间'];
const resultKeys=['buildType','buildVersion','useDate','part','partName','wh','whName','shipWh','shipName','target','min','max','riskTarget','riskReorder','floor','floorTarget','floorReorder','adjustTarget','adjustReorder','adjustReason','weekly','weeklyDate','weeklySales','monthly','monthlyDate','monthlySales','volatility','purchaseDays','transferDays','cycle','days','start','end','rate','service','abc','planner','updated'];
function normalQuantile(p){
 if(!(p>0&&p<1))return null;
 const a=[-39.6968302866538,220.946098424521,-275.928510446969,138.357751867269,-30.6647980661472,2.50662827745924],b=[-54.4760987982241,161.585836858041,-155.698979859887,66.8013118877197,-13.2806815528857],c=[-.00778489400243029,-.322396458041136,-2.40075827716184,-2.54973253934373,4.37466414146497,2.93816398269878],d=[.00778469570904146,.32246712907004,2.445134137143,3.75440866190742];
 let q,r,z;if(p<.02425){q=Math.sqrt(-2*Math.log(p));z=(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1);}else if(p>1-.02425){q=Math.sqrt(-2*Math.log(1-p));z=-(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1);}else{q=p-.5;r=q*q;z=((((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q)/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1);}return Number(z.toFixed(6));
}
const schemas={
 purchase:{title:'采购LT',cols:[...partCols,F('planner','计划员'),sel('effectiveSource','取值来源',['人工配置','分位数']),n('manualLt','人工配置LT'),n('samples','样本数'),n('q25','25分位数'),n('q50','50分位数'),n('q75','75分位数'),n('q95','95分位数'),F('calcDate','分位数最新计算日期'),...meta],edit:['part','effectiveSource','manualLt','planner'],filters:['part','partName','effectiveSource','planner'],unique:['part'],note:'取值来源选「人工配置」时填写人工配置LT；选「分位数」时填写样本数和各分位值。建储计算引擎按优先级取采购LT：① 配件与供应商关系中默认供应商的采购LT（系统同步）→ ② 本页配置 → ③ 全局参数。分位数需样本数不少于12；全局参数作为系统级兜底在独立页面维护。'},
 service:{title:'目标满足率',cols:[sel('type','类型',types),...partCols,F('partAbc','配件ABC分类'),...whCols,abc,n('rate','目标满足率(%)'),F('service','服务水平'),...meta],edit:['type','wh','part','abc','rate','service'],filters:['type','part','partName','wh','abc'],unique:['type','wh','part','abc'],note:'配件类型必填配件；ABC类型必填ABC分类；仓库、目标满足率始终必填。服务水平按标准正态分布反函数Φ⁻¹(目标满足率/100)自动计算，保留6位小数，只读。'},
 stocking:{title:'备货规则',cols:[F('ruleNo','规则编号'),...partCols,...whCols,sel('allowed','是否允许备货',['允许','禁止']),F('start','生效日期','date'),sel('enabled','启停状态',['启用','停用']),F('remark','备注'),...meta],edit:['part','wh','allowed','start','enabled','remark'],filters:['part','partName','wh','allowed','enabled'],unique:['part','wh'],note:'以配件＋仓库为最小单元；支持多个配件与多个仓库组合配置，不包含收发货仓对应关系。'},
 transfer:{title:'库间LT',cols:[sel('shipWh','发货仓库编码',wh.options),F('shipName','发货仓库名称'),sel('receiveWh','收货仓库编码',wh.options),F('receiveName','收货仓库名称'),n('lt','库间LT'),...meta],edit:['shipWh','receiveWh','lt'],filters:['shipWh','receiveWh'],unique:['shipWh','receiveWh'],note:'按发货仓库到收货仓库的方向维护，不同方向分别配置。'},
 increase:{title:'增储天数',cols:[...whCols,...partCols,n('effectiveDays','当前生效增储天数'),F('effectiveStart','当前生效日期','date'),F('effectiveEnd','当前失效日期','date'),sel('expiryStatus','失效状态',['已失效','未失效']),F('applicant','申请人'),n('days','申请增储天数'),F('start','申请生效日期','date'),F('end','申请失效日期','date'),sel('status','审批状态',statusList),F('reason','申请原因'),...meta],edit:['wh','part','applicant','days','start','end','reason'],filters:['part','partName','wh','applicant','status','start','end','effectiveStart','effectiveEnd','expiryStatus'],unique:['part','wh','start','end'],note:'当前生效增储天数及起止日期取当前日期命中的已批准配置；申请天数及起止日期属于本次申请。审批中不覆盖原配置，批准后仍按有效期切换；审批通过后不允许撤销。同一建储类型、配件和仓库可配置多个不交叉的有效期，前条失效日可等于后条生效日。失效状态按当前失效日期判断，无日期显示—。计划员经两级审批，计划经理直接提交库存控制高级经理。'},
 cycle:{title:'计划周期',cols:[sel('type','类型',['配件计划周期','ABC分类计划周期']),...partCols,abc,n('cycle','计划周期'),...meta],edit:['type','part','abc','cycle'],filters:['type','part','partName','abc'],unique:['type','part','abc'],note:'配件类型必填配件；ABC类型必填ABC分类。PO计划周期选择7、15、30、60、90、180天；STO计划周期人工输入正整数。'},
 risk:{title:'配件风控线',cols:[...partCols,...whCols,...risk,...meta],edit:['part','wh',...risk.map(x=>x.key)],filters:['part','wh','minCoef','maxCoef','minDays','maxDays'],unique:['part','wh'],note:'四项风控参数作为一组配置；配件级优先，其次分类规则，再取全局参数。'},
 riskRule:{title:'配件多分类风控线',cols:[...whCols,rrm('abc','ABC分类',RR_ABC),rrm('xyz','XYZ分类',RR_XYZ),rrm('volume','体积分类',RR_VOLUME),rrm('amount','金额分类',RR_AMOUNT),...risk,...meta],edit:['wh','abc','xyz','volume','amount',...risk.map(x=>x.key)],filters:['wh','abc','xyz','volume','amount','minCoef','maxCoef','minDays','maxDays'],unique:['wh','abc','xyz','volume','amount'],note:'按仓库及分类组合维护；四个分类维度均为必填、可多选，不选「全部」通配；「空值」是真实数据值，仅匹配该维度为空的配件。可在单个维度一次勾选多个分类覆盖多类配件；同一建储类型＋仓库下，任意两条规则须至少在一个维度互斥，确保一个配件只命中唯一规则。'},
 result:{title:'建储水位线计算结果',cols:resultLabels.map((label,i)=>resultKeys[i]==='buildType'?sel('buildType',label,['PO 建储','STO 建储']):resultKeys[i]==='useDate'?F('useDate',label,'date'):resultKeys[i]==='part'?part:resultKeys[i]==='wh'?{...wh,label}:resultKeys[i]==='shipWh'?sel('shipWh',label,wh.options):resultKeys[i]==='abc'?abc:F(resultKeys[i],label)),edit:['adjustTarget','adjustReorder','adjustReason'],filters:['buildType','buildVersion','useDate','part','partName','wh','shipWh','abc','planner'],unique:['buildType','buildVersion','useDate','part','wh','shipWh'],note:'固定演示结果，不代表已实现生产计算引擎。先展示水位线及风控、兜底、调整结果，再展示周月预测及其他参数；不适用字段留空。'}
};
const cycleOptions=[7,15,30,60,90,180];
/* ===== 采购LT 本页配置值读取（effectiveSource 为用户选择）===== */
const PURCHASE_MIN_SAMPLES=12;
const purchaseHas=v=>v!==''&&v!=null&&Number.isFinite(Number(v));
function purchaseConfig(r){
 const src=String(r.effectiveSource||'');
 if(src==='分位数'){
  if(Number(r.samples)>=PURCHASE_MIN_SAMPLES&&purchaseHas(r.q50))return Number(r.q50);
  // 分位数样本不足时，退而用 manualLt（如有）
  if(purchaseHas(r.manualLt))return Number(r.manualLt);
  return null;
 }
 if(src==='人工配置'&&purchaseHas(r.manualLt))return Number(r.manualLt);
 return null; /* 未配置 */
}
/* 建储结果页可 import 此函数，取值优先级：① 配件供应商LT → ② 本页配置 → ③ 全局参数 */
function purchaseEffective(r,supplierLt=null,globalLt=null){
 if(purchaseHas(supplierLt))return{lt:Number(supplierLt),source:'系统同步'};
 const cfg=purchaseConfig(r);
 if(cfg!=null)return{lt:cfg,source:'配置表'};
 if(purchaseHas(globalLt))return{lt:Number(globalLt),source:'全局参数'};
 return{lt:null,source:'—'};
}
function purchaseFields(r){return {};} /* 配置页不再系统写入字段 */
/* 配件号 / 仓库编码类条件支持批量查询：Excel 多行或逗号/分号/制表符分隔 */
const BATCH_KEYS=['part','wh','shipWh','receiveWh'];
function parseBatch(v){if(v==null)return [];return String(v).split(/[\n\r,，;；\t]+/).map(s=>s.trim()).filter(Boolean);}
function matchBatch(recordValue,q){const t=parseBatch(q);if(!t.length)return true;const v=String(recordValue==null?'':recordValue).trim().toUpperCase();if(t.length===1)return v.includes(t[0].toUpperCase());return t.some(x=>x.toUpperCase()===v);}
const buildTypes=['PO 建储','STO 建储'];
const buildTypePages=['service','increase','risk','riskRule','cycle'];
for(const k of buildTypePages){schemas[k].cols.unshift(sel('buildType','建储类型',buildTypes));schemas[k].edit.unshift('buildType');schemas[k].filters.unshift('buildType');schemas[k].unique.unshift('buildType');}
const names=['机油滤清器','空气滤清器','前制动片','燃油泵','冷却液管','点火线圈','车门锁','转向机'];
const whNames=network.names;
const today=()=>shanghaiDate();
const stamp=()=>new Date().toLocaleString('sv-SE');
// 周版本按ISO周历：周一开周，周四所属年份为周历年；日期用上海时区。
function shanghaiDate(){return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());}
function isoWeekVersion(date){const d=new Date(date+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+4-(d.getUTCDay()||7));const y=d.getUTCFullYear();const start=new Date(Date.UTC(y,0,1));return y+'-W'+String(Math.ceil(((d-start)/86400000+1)/7)).padStart(2,'0');}
function resultPeriod(type,index=0,reference=shanghaiDate()){const d=new Date(reference+'T00:00:00Z');let useDate;if(type==='PO 建储')useDate=reference.slice(0,7)+'-01';else{d.setUTCDate(d.getUTCDate()-((d.getUTCDay()+6)%7)+(Math.floor(index/2)%2)*7);useDate=d.toISOString().slice(0,10);}return{buildVersion:isoWeekVersion(reference),useDate};}
function decorate(r){if(r.rate!==undefined)r.service=normalQuantile(Number(r.rate)/100);if(r.applicant)r.approvalPath=highestApplicantRole(r)==='计划经理'?'计划经理 → 库存控制高级经理':'计划员 → 计划经理 → 库存控制高级经理';r.partName=r.part?names[part.options.indexOf(r.part)]||'演示配件':'';r.whName=whNames[r.wh]||'';r.shipName=whNames[r.shipWh]||'';r.receiveName=whNames[r.receiveWh]||'';return r;}
function effective(r,date=today()){
 const versions=[...(r.approvedVersions||[]),...(r.approved?[r.approved]:[]),...(r.status==='审批通过'?[r]:[])];
 const snap=versions.findLast(s=>s.start<=date);
 if(snap&&date<snap.end)return{days:Number(snap.days),start:snap.start,end:snap.end,status:snap===r?'生效中':'原配置生效中'};
 const latest=snap||versions.at(-1);
 return{days:0,start:'',end:'',status:!latest?'未生效':date<latest.start?'待生效':'已失效'};
}
function effectiveFields(r,date=today()){const snap=effective(r,date);const versions=[...(r.approvedVersions||[]),...(r.approved?[r.approved]:[]),...(r.status==='审批通过'?[r]:[])];const expired=snap.status==='已失效'?versions.findLast(v=>v.start<=date):null;const start=snap.start||expired?.start||'',end=snap.end||expired?.end||'';return{effectiveDays:snap.days,effectiveStart:start,effectiveEnd:end,expiryStatus:end?(date>=end?'已失效':'未失效'):'—'};}
function seed(key){return Array.from({length:key==='increase'?12:key==='transfer'?network.routes.length:20},(_,i)=>{
 let r={...(buildTypePages.includes(key)?{buildType:buildTypes[Math.floor(i/6)%2]}:{}),id:key+'-'+i,part:part.options[i%8],wh:wh.options[i%wh.options.length],abc:['A','B','C','D','E'][i%5],modifier:'演示用户',updated:stamp()};
 if(key==='purchase'){const cfg=[{s:''},{s:'人工配置'},{s:'分位数'},{s:'人工配置'},{s:'分位数'},{s:'分位数',samples:6},{s:''},{s:'人工配置'}][i%8];Object.assign(r,{part:part.options[i%8],planner:['张计划','李计划'][i%2],effectiveSource:cfg.s,manualLt:cfg.s==='人工配置'?25+i:'',samples:cfg.samples??(32+i*3),q25:18+i,q50:24+i,q75:30+i,q95:40+i,calcDate:today()});}
 if(key==='service'){r.type=types[i%2];r.rate=95+i%5;r.service='';r.partAbc='A';if(i%2)r.part='';else r.abc='';r.wh=wh.options[i%wh.options.length];}
 if(key==='stocking')Object.assign(r,{ruleNo:'STK'+String(i+1).padStart(4,'0'),allowed:i%3?'允许':'禁止',start:today(),enabled:i%4?'启用':'停用',remark:'演示备货配置'});
 if(key==='transfer'){r.shipWh=network.routes[i%network.routes.length].from;r.receiveWh=network.routes[i%network.routes.length].to;r.lt=2+i%6;}
 if(key==='increase'){r.part=part.options[i%8];r.wh=wh.options[i%wh.options.length];Object.assign(r,{applicant:i>=6?'王经理（计划经理）':'张计划（计划员）',days:3+i,start:'2026-01-01',end:'2030-01-01',status:statusList[i%6],reason:'旺季备货需求',history:[]});if(i>=6&&r.status==='待计划经理确认')r.status='待库存控制高级经理确认';if(i>=6)r.start=today();if(i>=6&&i%6!==3)r.approved={days:2,start:'2026-01-01',end:'2027-01-01'};r.history=mockApprovalHistory(r);}
 if(key==='cycle'){r.type=i%2?'ABC分类计划周期':'配件计划周期';r.cycle=r.buildType==='PO 建储'?cycleOptions[i%cycleOptions.length]:7+i%4*7;if(i%2)r.part='';else r.abc='';}
 if(key==='risk'||key==='riskRule')Object.assign(r,{minCoef:0.8,minDays:-2,maxCoef:1.2,maxDays:3});
 if(key==='riskRule'){
  // 演示数据：四个分类必填多选，不使用「全部」；按维度取值穷举分区，确保同一建储类型＋仓库下规则互斥
  const allXyz=['X','Y','Z','空值'],allVol=['特大件','大件','中件','中小件','小件','未知','空值'],allAmt=['P25','P50','P75','P100','0','空值'];
  const partition=[
   {abc:['A','B','C'],xyz:['X','Y'],volume:allVol,amount:allAmt},
   {abc:['A','B','C'],xyz:['Z'],volume:allVol,amount:allAmt},
   {abc:['A','B','C'],xyz:['空值'],volume:allVol,amount:allAmt},
   {abc:['D','E'],xyz:allXyz,volume:['大件','中小件'],amount:allAmt},
   {abc:['D','E'],xyz:allXyz,volume:['特大件','中件','小件','未知','空值'],amount:allAmt},
   {abc:['S0','S1'],xyz:allXyz,volume:allVol,amount:['P25','P50']},
   {abc:['S0','S1'],xyz:allXyz,volume:allVol,amount:['P75','P100','0','空值']},
   {abc:['S2','S3'],xyz:allXyz,volume:allVol,amount:allAmt},
   {abc:['空值'],xyz:allXyz,volume:allVol,amount:allAmt}
  ];
  Object.assign(r,JSON.parse(JSON.stringify(partition[i%partition.length])),{buildType:buildTypes[Math.floor(i/partition.length)%buildTypes.length],wh:wh.options[Math.floor(i/(partition.length*buildTypes.length))%wh.options.length]});
 }
 if(key==='result')Object.assign(r,{buildType:i%2?'STO 建储':'PO 建储',shipWh:i%2?wh.options[(Math.floor(i/8)+1)%4]:'',target:120+i*8,min:80+i*4,max:180+i*8,riskTarget:120+i*8,riskReorder:i%2?'':85+i*4,floor:i%2?'':100,floorTarget:i%2?'':Math.max(120+i*8,100),floorReorder:i%2?'':85+i*4,adjustTarget:'',adjustReorder:'',adjustReason:'',weekly:i%2?35+i:'',weeklyDate:i%2?today():'',weeklySales:i%2?31+i:'',monthly:i%2?'':145+i,monthlyDate:i%2?'':today(),monthlySales:i%2?'':137+i,volatility:4.2,purchaseDays:i%2?'':30,transferDays:i%2?3:'',cycle:7,days:5,start:'2026-01-01',end:'2030-01-01',rate:98,service:'',planner:'张计划'});
 if(key==='result')Object.assign(r,resultPeriod(r.buildType,i));
 return decorate(r);
 }).filter((r,i,arr)=>arr.findIndex(x=>uniqueKey(key,x)===uniqueKey(key,r))===i);}
function migrate(key,rows){const out=rows.map((row,index)=>{const r=JSON.parse(JSON.stringify(row));if(key==='purchase'){// 旧 method → effectiveSource 映射：不配置/系统同步→'', 手工维护/人工配置→人工配置, X分位数→分位数
 const m=String(r.method||'');
 if(m==='人工配置'||m==='手工维护')r.effectiveSource=r.effectiveSource||'人工配置';
 else if(m.endsWith('分位数')||m==='50分位数'||m==='25分位数'||m==='75分位数'||m==='95分位数')r.effectiveSource=r.effectiveSource||'分位数';
 else if(!r.effectiveSource)r.effectiveSource='';
 // 旧 lt → manualLt
 r.manualLt=purchaseHas(r.manualLt)?r.manualLt:((r.effectiveSource==='人工配置'&&purchaseHas(r.lt))?r.lt:'');
 delete r.method;delete r.lt;delete r.syncLt;delete r.globalLt;delete r.globalKey;delete r.iposLt;delete r.iposTime;delete r.effectiveLt;delete r.conflict;}if(key==='riskRule'){const amtMap={'P0~P25':'P25','P25~P50':'P50','P50~P75':'P75','P75 以上':'P100'},volMap={'大':'大件','中':'中件','小':'小件'};const mig=(v,map,d)=>{const mapped=Array.isArray(v)?v.map(x=>map[x]||x):[map[v]||v];const opts=schemas.riskRule.cols.find(c=>c.key===d).options;const out=rrSet(mapped).filter(x=>opts.includes(x));return out;};r.amount=mig(r.amount,amtMap,'amount');r.volume=mig(r.volume,volMap,'volume');r.abc=mig(r.abc,{},'abc');r.xyz=mig(r.xyz,{},'xyz');}if(key==='increase'){const rename=v=>typeof v==='string'?v.replace(/库存高级经理/g,'库存控制高级经理'):v;r.applicant=r.applicant||'张计划（计划员）';if(!r.history?.length)r.history=mockApprovalHistory(r);else for(const h of r.history)if(!h.after)h.after={days:r.days,start:r.start,end:r.end,reason:r.reason};r.status=rename(r.status);r.modifier=rename(r.modifier);for(const h of r.history||[]){h.role=rename(h.role);h.action=rename(h.action);}}if(key==='result'){if(r.buildType==='采购建储')r.buildType='PO 建储';if(r.buildType==='STO调拨建储')r.buildType='STO 建储';const period=resultPeriod(r.buildType,index);if(!r.buildVersion)r.buildVersion=period.buildVersion;if(!r.useDate)r.useDate=period.useDate;}else if(buildTypePages.includes(key)&&!r.buildType)r.buildType='PO 建储';return decorate(r);});if(buildTypePages.includes(key)&&!out.some(r=>r.buildType==='STO 建储'))for(const r of seed(key).filter(r=>r.buildType==='STO 建储')){if(!out.some(x=>uniqueKey(key,x)===uniqueKey(key,r)))out.push({...r,id:r.id+'-sto'});}return out;}
function uniqueKey(key,r){return schemas[key].unique.map(k=>r[k]??'').join('|');}
function isDisabled(key,f,r){return (key==='increase'&&f==='applicant')||(key==='service'&&f==='service')||(key==='increase'&&['applicant','buildType','part','wh'].includes(f)&&!!r.id)||(['service','cycle'].includes(key)&&((f==='abc'&&String(r.type).startsWith('配件'))||(f==='part'&&String(r.type).startsWith('ABC'))))||(key==='purchase'&&f==='manualLt'&&r.effectiveSource!=='人工配置')||(key==='result'&&f==='adjustReorder'&&r.buildType!=='PO 建储');}
function required(key,f,r){return !(key==='increase'&&f==='part')&&!['remark','adjustReorder'].includes(f)&&(!isDisabled(key,f,r)||(key==='increase'&&['buildType','part','wh'].includes(f)));}
function normalize(key,row){const r=JSON.parse(JSON.stringify(row));for(const k in r)if(typeof r[k]==='string')r[k]=r[k].trim();if(key==='riskRule')for(const d of RR_DIMS)r[d]=rrSet(r[d]);if(key==='increase')for(const k of ['effectiveDays','effectiveStart','effectiveEnd','effectiveStatus','expiryStatus'])delete r[k];if(['service','cycle'].includes(key)){if(String(r.type).startsWith('配件'))r.abc='';else r.part='';}if(key==='cycle'&&r.cycle!==''&&r.cycle!=null)r.cycle=Number(r.cycle);if(key==='purchase'){if(r.effectiveSource!=='人工配置')r.manualLt='';}return decorate(r);}
function validate(key,r,rows=[],id){
 const s=schemas[key];let errors=[];
 for(const k of s.edit){const f=s.cols.find(c=>c.key===k);const v=r[k];if(required(key,k,r)&&f.type!=='multi'&&(v===''||v==null))errors.push(f.label+'必填');if(v!==''&&v!=null&&f.type==='select'&&!f.options.includes(v))errors.push(f.label+'不在可选值中');if(f.type==='multi'){const vals=rrSet(v);if(!vals.length)errors.push(f.label+'必填，请选择分类');if(vals.some(x=>!f.options.includes(x)))errors.push(f.label+'含不支持的分类值');}if(v!==''&&v!=null&&f.type==='number'&&!Number.isFinite(Number(v)))errors.push(f.label+'必须为数值');}
 if(key==='stocking'&&!/^\d{4}-\d{2}-\d{2}$/.test(r.start||''))errors.push('请填写有效生效日期');
 if(key==='service'&&!(Number(r.rate)>0&&Number(r.rate)<100&&/^\d+(\.\d{1,2})?$/.test(String(r.rate))))errors.push('目标满足率须大于0且小于100，最多两位小数');
 if(['cycle','transfer'].includes(key)&&!(Number(r[key==='cycle'?'cycle':'lt'])>0&&Number.isInteger(Number(r[key==='cycle'?'cycle':'lt']))))errors.push('周期/LT须为正整数');
 if(key==='cycle'&&r.buildType==='PO 建储'&&!cycleOptions.includes(Number(r.cycle)))errors.push('PO建储计划周期仅允许7、15、30、60、90、180天');
 if(key==='purchase'){if(r.effectiveSource==='人工配置'&&!(Number(r.manualLt)>0&&/^\d+(\.\d{1,2})?$/.test(String(r.manualLt))))errors.push('人工配置LT须为正数，最多两位小数');if(r.effectiveSource==='分位数'&&Number(r.samples)<PURCHASE_MIN_SAMPLES)errors.push('该配件样本数不足'+PURCHASE_MIN_SAMPLES+'，不能使用分位数方式，请改为人工配置');}
 if(key==='transfer'&&r.shipWh===r.receiveWh)errors.push('发货与收货仓库不能相同');
 if(key==='increase'){if(Array.from(r.reason||'').length>200)errors.push('申请原因不能超过200字');if(!(Number(r.days)>=0&&Number.isInteger(Number(r.days))))errors.push('增储天数须为非负整数');if(!(r.start<r.end))errors.push('失效日期必须晚于生效日期');if(r.end<=today())errors.push('失效日期必须晚于今天');}
 if(key==='risk'||key==='riskRule'){for(const k of ['minCoef','maxCoef'])if(!(Number(r[k])>0&&Number(r[k])<10&&/^\d+(\.\d{1,2})?$/.test(String(r[k]))))errors.push('风控系数须在0和10之间，最多两位小数');for(const k of ['minDays','maxDays'])if(!(Number.isInteger(Number(r[k]))&&Number(r[k])>-100&&Number(r[k])<100))errors.push('调整天数须为-99至99的整数');}
 if(key==='result'){if(!(Number(r.adjustTarget)>=0&&Number.isInteger(Number(r.adjustTarget))))errors.push('调整后目标库存须为非负整数');if(r.adjustReorder!==''&&r.adjustReorder!=null&&!(Number.isInteger(Number(r.adjustReorder))&&Number(r.adjustReorder)>=0&&Number(r.adjustReorder)<=Number(r.adjustTarget)))errors.push('调整后再订购点须为非负整数且不大于调整后目标库存');}
 if(key==='increase'&&rows.some(x=>x.id!==id&&['buildType','part','wh'].every(k=>x[k]===r[k])&&[{start:x.start,end:x.end},...(x.approved?[x.approved]:[])].some(v=>r.start<v.end&&v.start<r.end)))errors.push('同一建储类型、配件和仓库的日期范围不允许交叉（生效日包含、失效日不包含）');
 if(key==='riskRule'){
  const conflict=rows.find(x=>rrConflict(x,r));
  if(conflict){const desc=RR_DIMS.map(d=>RR_LABELS[d]+'='+rrText(r[d])).join('、');errors.push('本规则（'+desc+'）与已有规则重叠，同一配件可能命中多条；请至少调整一个分类维度，使取值范围与已有规则无交集');}
 }else if(rows.some(x=>x.id!==id&&uniqueKey(key,x)===uniqueKey(key,r)))errors.push('该维度配置已存在，请修改已有记录');
 return [...new Set(errors)];
}
function highestApplicantRole(r){const roles=r.applicantRoles||String(r.applicant||'');return (Array.isArray(roles)?roles:roles.split(/[、，,（）]/)).includes('计划经理')?'计划经理':'计划员';}
function allowedActions(r){return ['待审批','已驳回','已撤回'].includes(r.status)?['确认']:r.status==='待计划经理确认'?['计划经理确认','驳回','撤回']:r.status==='待库存控制高级经理确认'?['库存控制高级经理确认','驳回','撤回']:[];}
const transitions={确认:{from:'待审批',to:'待计划经理确认',role:'操作人'},计划经理确认:{from:'待计划经理确认',to:'待库存控制高级经理确认',role:'计划经理'},库存控制高级经理确认:{from:'待库存控制高级经理确认',to:'审批通过',role:'库存控制高级经理'}};
function actionRole(action,status){return transitions[action]?.role||(action==='撤回'?'操作人':status==='待计划经理确认'?'计划经理':'库存控制高级经理');}
function transition(rows,action,role,reason){
 if(!rows.length)throw Error('请选择记录');
 if(rows.some(r=>r.status==='审批通过')&&['撤回','驳回','撤销'].includes(action))throw Error('审批通过后不允许撤销、撤回或驳回，请发起修改申请');
 if(new Set(rows.map(x=>x.status)).size!==1)throw Error('批量操作须选择同一审批状态的记录');
 const t=transitions[action];
 if(t&&rows.some(r=>!allowedActions(r).includes(action)))throw Error('所选状态不支持'+action);
 if(t&&role!==t.role)throw Error('请切换为'+t.role+'角色');
 if(['驳回','撤回'].includes(action)){if(!['待计划经理确认','待库存控制高级经理确认'].includes(rows[0].status))throw Error('仅审批中的记录支持'+action);if(action==='驳回'&&role!==(rows[0].status==='待计划经理确认'?'计划经理':'库存控制高级经理'))throw Error('请切换为当前审批角色');if(action==='撤回'&&role!=='操作人')throw Error('请切换为操作人');if(action==='驳回'&&!String(reason||'').trim())throw Error('请填写驳回原因');}
 if(!t&&!['驳回','撤回'].includes(action))throw Error('不支持该操作');
 return rows.map(r=>{const next=JSON.parse(JSON.stringify(r));if(action==='确认'){next.submission={role:highestApplicantRole(r),applicant:r.applicant,at:stamp(),path:highestApplicantRole(r)==='计划经理'?['库存控制高级经理']:['计划经理','库存控制高级经理']};}next.status=t?(action==='确认'&&next.submission.role==='计划经理'?'待库存控制高级经理确认':t.to):action==='驳回'?'已驳回':'已撤回';if(next.status==='审批通过'){next.approvedVersions=next.approvedVersions||[];if(next.approved)next.approvedVersions.push({...next.approved});next.approved={days:next.days,start:next.start,end:next.end};}next.history=next.history||[];next.history.push({at:stamp(),action,role,actor:action==='撤回'?r.applicant:'超级管理员',fromStatus:r.status,toStatus:next.status,reason:reason||'',after:{days:r.days,start:r.start,end:r.end,reason:r.reason||''}});next.modifier=role;next.updated=stamp();return next;});
}
function csvEncode(rows,cols){const cell=v=>Array.isArray(v)?v.join('、'):(v??'');return '\ufeff'+[cols.map(c=>c.label),...rows.map(r=>cols.map(c=>cell(r[c.key])))].map(row=>row.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(',')).join('\r\n');}
function csvParse(text){const rows=[];let row=[],cell='',quoted=false;for(let i=0;i<text.length;i++){let c=text[i];if(c==='"'){if(quoted&&text[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}else if(c===','&&!quoted){row.push(cell);cell='';}else if((c==='\n'||c==='\r')&&!quoted){if(c==='\r'&&text[i+1]==='\n')i++;row.push(cell);if(row.some(v=>v!==''))rows.push(row);row=[];cell='';}else cell+=c;}if(quoted)throw Error('CSV引号未闭合');row.push(cell);if(row.some(v=>v!==''))rows.push(row);if(rows[0])rows[0][0]=rows[0][0].replace(/^\ufeff/,'');return rows;}
function mockApprovalHistory(r){
 const manager=highestApplicantRole(r)==='计划经理',content={days:r.days,start:r.start,end:r.end,reason:r.reason};
 const base='2026-10-26 ';
 const events=[{action:'新增申请',at:base+'09:00:00',actor:r.applicant,role:manager?'计划经理':'计划员',toStatus:'待审批',after:content}];
 const add=(action,time,actor,status,reason='')=>events.push({action,at:base+time,actor,fromStatus:events.at(-1).toStatus,toStatus:status,reason,after:{...content}});
 if(r.status!=='待审批')add('确认','09:10:00',r.applicant,manager?'待库存控制高级经理确认':'待计划经理确认');
 if(!manager&&['待库存控制高级经理确认','审批通过'].includes(r.status))add('计划经理确认','10:00:00','王经理','待库存控制高级经理确认');
 if(r.status==='审批通过')add('库存控制高级经理确认','11:00:00','陈经理','审批通过');
 if(r.status==='已驳回')add('驳回','10:00:00',manager?'陈经理':'王经理','已驳回','请补充旺季需求依据');
 if(r.status==='已撤回')add('撤回','09:30:00',r.applicant,'已撤回','调整申请有效期后重新提交');
 return events;
}
function applicationLogs(row){
 const groups=[];let current;
 for(const h of row.history||[]){
  if(['新增申请','修改申请','导入申请'].includes(h.action)||!current){
   current={content:h.after||null,events:[],legacy:!h.after};groups.push(current);
  }
  current.events.push(h);
 }
 return groups.reverse().map((g,i)=>({number:groups.length-i,fields:[
  ['申请增储天数',g.content?.days??'—'],['申请生效日期',g.content?.start||'—'],['申请失效日期',g.content?.end||'—'],['申请原因',g.content?.reason||'—'],
  ...g.events.flatMap(h=>{
   const rejectionRole=h.role||(h.fromStatus==='待计划经理确认'?'计划经理':h.fromStatus==='待库存控制高级经理确认'?'库存控制高级经理':'');
   const action=h.action==='驳回'?rejectionRole+'驳回':h.action==='撤回'?'申请人撤回':h.action;
   const actor=h.action==='撤回'?row.applicant||h.actor||h.by:h.actor||h.by;
   return [[action+'时间',h.at||'—'],[action+'操作人',actor||'—'],...(['驳回','撤回'].includes(h.action)?[[action+'原因',h.reason||'—']]:[])];
  })
 ]}));
}
const api={applicationLogs,cycleOptions,highestApplicantRole,allowedActions,normalQuantile,schemas,seed,validate,normalize,transition,effective,effectiveFields,uniqueKey,csvParse,csvEncode,isDisabled,required,actionRole,migrate,isoWeekVersion,resultPeriod,RR_DIMS,rrSet,rrMatch,rrConflict,rrText};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
if(!root.Vue)return;
const {ref,reactive,computed,watch}=root.Vue;
root.JlrInventoryStrategy={props:{pageKey:String},setup(props){
 const key=computed(()=>props.pageKey.replace('strategy-',''));const schema=computed(()=>schemas[key.value]);
 const store=reactive({});for(const k of Object.keys(schemas)){try{const saved=JSON.parse(localStorage.getItem('jlr-strategy-network-v1-'+k));store[k]=Array.isArray(saved)?migrate(k,saved):seed(k);}catch{store[k]=seed(k);}}
 const persist=()=>{for(const k in store)localStorage.setItem('jlr-strategy-network-v1-'+k,JSON.stringify(store[k]));};
 // 保存首次补齐的版本与使用日期，后续刷新继续使用同一结果快照。
 localStorage.setItem('jlr-strategy-network-v1-result',JSON.stringify(store.result));
 const query=reactive({}),applied=ref({}),expanded=ref(false),selected=ref([]),hidden=ref([]);
 const modal=ref(false),mode=ref('new'),form=reactive({}),errors=ref([]),batch=ref(false),parts=ref([]),warehouses=ref([]),preview=ref([]),previewed=ref(false);
 const importOpen=ref(false),importText=ref(''),importRows=ref([]),importErrors=ref([]),importChecked=ref(false),actionOpen=ref(false),actionName=ref(''),actionIds=ref([]),actionReason=ref('');
 const deleteOpen=ref(false),deleted=ref([]);
 /* 配件号/仓库编码统一弹窗式批量录入（同配件扩展属性页） */
 const batchModalOpen=ref(false),batchModalField=ref(null),batchModalValue=ref('');
 const batchModalTokens=computed(()=>batchModalValue.value?parseBatch(batchModalValue.value).length:0);
 function openBatchModal(f){batchModalField.value=f;batchModalValue.value=String(query[f.key]||'');batchModalOpen.value=true;}
 function commitBatchModal(){if(batchModalField.value){const k=batchModalField.value.key;if(batchModalValue.value)query[k]=batchModalValue.value;else delete query[k];}batchModalOpen.value=false;}
 function clearBatchModal(){if(batchModalField.value)delete query[batchModalField.value.key];batchModalValue.value='';batchModalOpen.value=false;}
 const batchCount=(k)=>query[k]?parseBatch(query[k]).length:0;
 const notice=ref(''),noticeType=ref('success');const notify=(s,t='success')=>{notice.value=s;noticeType.value=t;};
 const rows=computed(()=>store[key.value].map(r=>key.value==='increase'?{...r,...effectiveFields(r)}:r));
 const filtered=computed(()=>rows.value.filter(r=>Object.entries(applied.value).every(([k,v])=>{if(v==null||v==='')return true;const match=k.match(/^(.*)_(min|max)$/);if(match){const raw=r[match[1]];const val=typeof raw==='number'?raw:String(raw??'');return val!==''&&val!=null&&(match[2]==='min'?val>=v:val<=v);}if(BATCH_KEYS.includes(k))return matchBatch(r[k],v);const ft=schema.value.cols.find(c=>c.key===k)?.type;if(ft==='multi')return rrSet(v).some(x=>rrSet(r[k]).includes(x));return ft==='select'?r[k]===v:String(r[k]??'').toLowerCase().includes(String(v).toLowerCase());})));
 const filterDefs=computed(()=>schema.value.filters.map(k=>schema.value.cols.find(x=>x.key===k)).filter(Boolean));
 const editDefs=computed(()=>schema.value.edit.map(k=>{const f=schema.value.cols.find(x=>x.key===k);return key.value==='cycle'&&k==='cycle'&&form.buildType==='PO 建储'?{...f,type:'select',options:cycleOptions}:f;}));
 const cols=computed(()=>[...schema.value.cols.filter(c=>!hidden.value.includes(c.key)).map(c=>({title:c.label,dataIndex:c.key,key:c.key,width:c.label.length>7?180:145,sorter:(a,b)=>typeof a[c.key]==='number'?a[c.key]-b[c.key]:String(a[c.key]??'').localeCompare(String(b[c.key]??''),'zh-CN')})),{title:'操作',key:'action',fixed:'right',width:key.value==='increase'?240:160}]);
 watch(()=>form.rate,()=>{if(key.value==='service')form.service=normalQuantile(Number(form.rate)/100);});
 watch(key,()=>{for(const k in query)delete query[k];applied.value={};selected.value=[];hidden.value=[];modal.value=false;notice.value='';expanded.value=false;});
 function search(){applied.value={...query};selected.value=[];}
 function remove(){const chosen=store[key.value].filter(r=>selected.value.includes(r.id));if(!chosen.length){notify('请选择记录','error');return;}if(key.value==='increase'&&chosen.some(r=>!['待审批','已驳回','已撤回'].includes(r.status))){notify('审批中或审批通过的记录不允许删除；整批未执行','error');return;}deleted.value=chosen.map(r=>({...r,_page:key.value}));store[key.value]=store[key.value].filter(r=>!selected.value.includes(r.id));selected.value=[];persist();deleteOpen.value=false;notify('已删除'+chosen.length+'条，可撤销本次删除');}
 function undoDelete(){const k=deleted.value[0]?._page;if(!k)return;if(deleted.value.some(r=>store[k].some(x=>uniqueKey(k,r)===uniqueKey(k,x)))){notify('配置维度已被重新创建，无法恢复','error');return;}store[k].unshift(...deleted.value.map(({_page,...r})=>r));deleted.value=[];persist();notify('已恢复上次删除记录');}
 function reset(){for(const k in query)delete query[k];search();}
 function open(r,detail=false){for(const k in form)delete form[k];mode.value=detail?'detail':r?'edit':'new';batch.value=false;preview.value=[];previewed.value=false;parts.value=[];warehouses.value=[];errors.value=[];
 Object.assign(form,r?JSON.parse(JSON.stringify(r)):{buildType:'PO 建储',type:schema.value.cols.find(x=>x.key==='type')?.options?.[0],effectiveSource:'',allowed:'允许',enabled:'启用',start:today(),end:'2030-01-01',status:'待审批',applicant:'超级管理员',remark:''});if(key.value==='riskRule')for(const d of RR_DIMS)form[d]=rrSet(form[d]);if(key.value==='purchase')Object.assign(form,{effectiveSource:form.effectiveSource??'',manualLt:form.manualLt??'',samples:form.samples??0});if(key.value==='increase')Object.assign(form,effectiveFields(r||{}));modal.value=true;}
 function buildTypeChange(){if(key.value==='cycle'&&form.buildType==='PO 建储'&&!cycleOptions.includes(Number(form.cycle)))form.cycle=null;}
 function typeChange(){if(['service','cycle'].includes(key.value)){form.part='';form.abc='';}if(key.value==='purchase'&&form.effectiveSource!=='人工配置')form.manualLt='';}
 function canEdit(r){return key.value!=='increase'||['待审批','审批通过','已驳回','已撤回'].includes(r.status);}
 function makePreview(){preview.value=parts.value.flatMap(p=>warehouses.value.map(w=>normalize('stocking',{...form,part:p,wh:w})));previewed.value=true;if(!preview.value.length)errors.value=['请至少选择一个配件和一个仓库'];else errors.value=[];}
 function save(){let payload=batch.value?preview.value.map(r=>normalize(key.value,{...r,...form,part:r.part,wh:r.wh})):[normalize(key.value,form)];if(batch.value&&!previewed.value){errors.value=['请先预览配件与仓库组合'];return;}if(!payload.length){errors.value=['没有可保存的配置'];return;}
 let issues=[];const existing=store[key.value];payload.forEach((r,i)=>{issues.push(...validate(key.value,r,[...existing,...payload.slice(0,i)],mode.value==='edit'?form.id:undefined).map(x=>`第${i+1}条：${x}`));});if(issues.length){errors.value=issues;return;}
 doSave(payload);}
 function doSave(payload){for(let r of payload){const existing=store[key.value];const old=existing.find(x=>x.id===r.id);if(key.value==='increase'){if(old&&!canEdit(old)){errors.value=['审批中不允许修改'];return;}if(old)r.applicant=old.applicant;r.applicant=old?.applicant||'超级管理员';if(old?.status==='审批通过')r.approved={days:old.days,start:old.start,end:old.end};r.status='待审批';r.history=r.history||[];r.history.push({at:stamp(),action:old?'修改申请':'新增申请',role:'操作人',actor:'超级管理员',fromStatus:old?.status||'—',toStatus:'待审批',before:old?{days:old.days,start:old.start,end:old.end}:null,after:{days:r.days,start:r.start,end:r.end,reason:r.reason||''}});}
 r.modifier='演示用户';r.updated=stamp();if(mode.value==='edit')existing.splice(existing.findIndex(x=>x.id===r.id),1,r);else{r.id=key.value+'-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);if(key.value==='stocking')r.ruleNo='STK'+Date.now().toString().slice(-8)+payload.indexOf(r);existing.unshift(r);}}
 persist();modal.value=false;errors.value=[];notify('已保存'+payload.length+'条本地配置');}
 function askAction(name,r){notice.value='';actionName.value=name;actionIds.value=r?[r.id]:[...selected.value];actionReason.value='';
   // 申请人点击「确认」直接执行，无需弹窗；计划经理 / 库存控制高级经理的审批、驳回、撤回保留弹窗
   if(name==='确认'){performAction();return;}
   actionOpen.value=true;}
 function performAction(){try{let chosen=store.increase.filter(r=>actionIds.value.includes(r.id));let next=transition(chosen,actionName.value,actionRole(actionName.value,chosen[0]?.status),actionReason.value);next.forEach(r=>store.increase.splice(store.increase.findIndex(x=>x.id===r.id),1,r));persist();if(actionOpen.value)actionOpen.value=false;selected.value=[];notify('已完成'+next.length+'条'+actionName.value);}catch(e){notify(e.message,'error');}}
 function actions(r){return key.value==='increase'?allowedActions(r):[];}
 function canAction(action){const chosen=store.increase.filter(r=>selected.value.includes(r.id));return chosen.length>0&&new Set(chosen.map(r=>r.status)).size===1&&chosen.every(r=>allowedActions(r).includes(action));}
 function download(content,name){const url=URL.createObjectURL(new Blob([content],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
 function exportData(all=false){let data=all?rows.value:filtered.value;download(csvEncode(data,schema.value.cols.filter(c=>all||!hidden.value.includes(c.key))),schema.value.title+(all?'-全量':'-查询结果')+'.csv');notify('已导出'+data.length+'条');}
 function template(){const fields=editDefs.value;download(csvEncode([],fields),schema.value.title+'-导入模板.csv');}
 async function upload(e){const file=e.target.files[0];if(file)importText.value=await file.text();e.target.value='';importChecked.value=false;}
 watch(importText,()=>{importChecked.value=false;importRows.value=[];importErrors.value=[];});
 function checkImport(){try{let table=csvParse(importText.value);if(table.length<2)throw Error('请提供表头及至少一行数据');let header=table.shift();let defs=editDefs.value;let unknown=header.filter(h=>!defs.some(f=>f.label===h));if(unknown.length)throw Error('不支持的导入字段：'+unknown.join('、'));if(new Set(header).size!==header.length)throw Error('导入表头不能重复');let out=[],issues=[];table.forEach((cells,i)=>{let r={};header.forEach((h,j)=>{let f=defs.find(f=>f.label===h);r[f.key]=cells[j]??'';});r=normalize(key.value,r);const err=validate(key.value,r,[...store[key.value],...out]);err.forEach(s=>issues.push(`第${i+2}行：${s}`));out.push(r);});importRows.value=out;importErrors.value=issues;importChecked.value=true;}catch(e){importErrors.value=[e.message];importChecked.value=false;}}
 function commitImport(){if(!importChecked.value||importErrors.value.length||!importRows.value.length)return;let errs=[];importRows.value.forEach((r,i)=>errs.push(...validate(key.value,r,[...store[key.value],...importRows.value.slice(0,i)])));if(errs.length){importErrors.value=errs;return;}importRows.value.forEach((r,i)=>{r.id=key.value+'-import-'+Date.now()+'-'+i;r.updated=stamp();r.modifier='演示用户';if(key.value==='increase'){r.applicant='超级管理员';r.status='待审批';r.history=[{at:stamp(),action:'导入申请',role:'操作人',actor:'超级管理员',toStatus:'待审批',after:{days:r.days,start:r.start,end:r.end,reason:r.reason||''}}];}if(key.value==='stocking')r.ruleNo='IMP'+Date.now()+'-'+i;store[key.value].unshift(r);});persist();importOpen.value=false;notify('已导入'+importRows.value.length+'条，全部校验通过');}
 const format=(r,k)=>Array.isArray(r[k])?(r[k].length?r[k].join('、'):'—'):(r[k]===null||r[k]===undefined||r[k]===''?'—':r[k]);
 return{applicationLogs,key,schema,rows,query,expanded,selected,filterDefs,editDefs,cols,filtered,search,reset,open,canEdit,modal,mode,form,errors,typeChange,buildTypeChange,disabled:(f)=>isDisabled(key.value,f,form),required:(f)=>required(key.value,f,form),save,batch,parts,warehouses,preview,previewed,makePreview,partOptions:part.options,whOptions:wh.options,whNames,askAction,actions,canAction,actionOpen,actionName,actionReason,performAction,exportData,hidden,importOpen,importText,importRows,importErrors,importChecked,template,upload,checkImport,commitImport,notice,noticeType,format,deleteOpen,deleted,remove,undoDelete,batchModalOpen,batchModalField,batchModalValue,batchModalTokens,openBatchModal,commitBatchModal,clearBatchModal,batchCount};
 },template:`
 <section class="strategy-page">
  <div class="strategy-heading"><div><h2>{{schema.title}}</h2></div></div>
  <a-alert v-if="notice" :message="notice" :type="noticeType" show-icon closable @close="notice=''" style="margin-bottom:12px"/>
  <div class="card strategy-query"><div class="strategy-grid"><label v-for="f in filterDefs.slice(0,expanded?99:3)" :key="f.key"><span>{{f.label}}</span><a-button v-if="['part','wh','shipWh','receiveWh'].includes(f.key)" @click="openBatchModal(f)" style="width:200px;text-align:left"><span style="color:#8c8c8c">{{ query[f.key] || ('点击录入'+f.label) }}</span><span v-if="batchCount(f.key)" style="margin-left:auto;color:#1677ff">{{ batchCount(f.key) }} 个</span></a-button><a-select v-else-if="f.type==='select'" v-model:value="query[f.key]" allow-clear show-search :options="f.options.map(x=>({value:x,label:x}))" placeholder="全部"/><a-select v-else-if="f.type==='multi'" v-model:value="query[f.key]" mode="multiple" allow-clear :max-tag-count="'responsive'" :options="f.options.map(x=>({value:x,label:x}))" placeholder="全部" style="width:100%"/><div v-else-if="f.type==='number'||f.type==='date'" style="display:flex;gap:6px"><a-input v-model:value="query[f.key+'_min']" :type="f.type==='date'?'date':'number'" placeholder="开始范围"/><span>～</span><a-input v-model:value="query[f.key+'_max']" :type="f.type==='date'?'date':'number'" placeholder="结束范围"/></div><a-input v-else v-model:value="query[f.key]" allow-clear :placeholder="'请输入'+f.label" @pressEnter="search"/></label></div><div class="strategy-query-actions"><a-button type="primary" @click="search">查询</a-button><a-button @click="reset">重置</a-button><a-button type="link" @click="expanded=!expanded">{{expanded?'收起':'展开'}}条件</a-button></div></div>
  <div class="card"><div class="strategy-toolbar"><a-button v-if="key!=='result'" type="primary" @click="open(null)">新增</a-button><a-button v-if="key!=='result'" @click="importOpen=true;importText=''">导入</a-button><a-button v-if="key!=='result'" danger :disabled="!selected.length" @click="deleteOpen=true">删除</a-button><a-button v-if="deleted.length" @click="undoDelete">撤销删除</a-button><a-button @click="exportData(false)">导出</a-button><a-button @click="exportData(true)">全量导出</a-button><span style="margin-left:auto;color:#85909f">共 {{filtered.length}} 条</span></div>
  <div v-if="key==='increase'" class="strategy-approval"><span>已选 {{selected.length}} 条</span><a-button v-for="a in ['确认','计划经理确认','库存控制高级经理确认','驳回','撤回']" :key="a" size="small" :disabled="!canAction(a)" @click="askAction(a)">{{a}}</a-button></div>
  <a-table :columns="cols" :data-source="filtered" row-key="id" size="middle" :scroll="{x:'max-content'}" :pagination="{pageSize:10,showSizeChanger:true,pageSizeOptions:['10','20','50'],showTotal:n=>'共 '+n+' 条'}" :row-selection="key!=='result'?{selectedRowKeys:selected,onChange:keys=>selected=keys,preserveSelectedRowKeys:false}:undefined"><template #bodyCell="{column,record}"><template v-if="column.key==='action'"><a @click="open(record,true)">详情</a><a v-if="key==='increase'" style="margin-left:12px" @click="open(record,true);mode='logs'">审批日志</a><a v-if="canEdit(record)" style="margin-left:12px" @click="open(record)">{{key==='result'?'调整':'修改'}}</a></template><a-tag v-else-if="column.key==='status'" :color="record.status==='审批通过'?'green':record.status==='已驳回'?'red':'blue'">{{record.status}}</a-tag><a-tag v-else-if="column.key==='effectiveSource'" :color="record.effectiveSource==='IPOS同步'?'blue':record.effectiveSource==='人工配置'?'orange':record.effectiveSource==='分位数'?'purple':record.effectiveSource==='缺失'?'red':'default'">{{record.effectiveSource}}</a-tag><b v-else-if="column.key==='effectiveLt'">{{record.effectiveLt===''||record.effectiveLt==null?'—':record.effectiveLt}}</b><template v-else>{{format(record,column.key)}}</template></template></a-table>
  </div><div class="strategy-footnote">{{schema.note}}</div>
  <a-modal v-model:open="modal" :title="(mode==='logs'?'审批日志':mode==='detail'?'详情':mode==='new'?'新增':'修改')+' · '+schema.title" :width="920" :footer="null" :mask-closable="false"><a-alert v-if="errors.length" type="error" :message="errors.join('；')" show-icon style="margin-bottom:16px"/>
   <template v-if="mode==='logs'"><p>{{form.buildType}} · {{form.part}} · {{form.wh}} · 申请人：{{form.applicant}}</p><a-empty v-if="!form.history?.length" description="暂无申请及审批记录"/><div v-for="g in applicationLogs(form)" :key="g.number" class="strategy-history" style="margin-bottom:20px"><h4>第 {{g.number}} 次申请</h4><a-descriptions bordered :column="2" size="small"><a-descriptions-item v-for="(f,i) in g.fields" :key="i" :label="f[0]">{{f[1]}}</a-descriptions-item></a-descriptions></div></template><template v-else-if="mode==='detail'"><a-descriptions bordered :column="2" size="small"><a-descriptions-item v-for="f in schema.cols" :key="f.key" :label="f.label">{{format(form,f.key)}}</a-descriptions-item></a-descriptions><h4 v-if="form.history?.length" style="margin-top:20px">操作记录</h4><div v-for="(h,i) in form.history" :key="i" class="strategy-history">{{h.at}} · {{h.role}} · {{h.action}} {{h.reason}}</div></template>
   <template v-else><a-checkbox v-if="key==='stocking'&&mode==='new'" v-model:checked="batch" @change="previewed=false;preview=[]" style="margin-bottom:20px">批量配置配件与仓库</a-checkbox>
    <template v-if="key==='purchase'"><h4>配置说明</h4><a-alert type="info" show-icon style="margin-bottom:16px" message="取值来源选「人工配置」时填写人工配置LT；选「分位数」时填写样本数和各分位值。建储计算引擎按优先级取采购LT：① 配件与供应商关系（默认供应商，系统同步）→ ② 本页配置 → ③ 全局参数。"/></template>
    <template v-if="key==='increase'"><h4>当前生效配置</h4><a-descriptions bordered :column="1" size="small" style="margin-bottom:20px"><a-descriptions-item label="当前生效增储天数">{{format(form,'effectiveDays')}}</a-descriptions-item><a-descriptions-item label="当前生效日期">{{format(form,'effectiveStart')}}</a-descriptions-item><a-descriptions-item label="当前失效日期">{{format(form,'effectiveEnd')}}</a-descriptions-item></a-descriptions><h4>本次申请配置</h4></template>
    <div v-if="batch" class="strategy-grid"><label><span>配件（多选） *</span><a-select v-model:value="parts" mode="multiple" show-search option-filter-prop="label" :options="partOptions.map(x=>({value:x,label:x}))" @change="previewed=false;preview=[]"/></label><label><span>仓库（多选） *</span><a-select v-model:value="warehouses" mode="multiple" show-search option-filter-prop="label" :options="whOptions.map(x=>({value:x,label:x+' '+whNames[x]}))" @change="previewed=false;preview=[]"/></label></div>
    <div class="strategy-grid"><label v-for="f in editDefs.filter(x=>!batch||!['part','wh'].includes(x.key))" :key="f.key" :style="key==='increase'&&f.key==='reason'?{gridColumn:'1 / -1'}:{}"><span><b v-if="required(f.key)" style="color:#ff4d4f">* </b>{{f.label}}</span><a-textarea v-if="key==='increase'&&f.key==='reason'" v-model:value="form[f.key]" :rows="4" :maxlength="200" show-count placeholder="请输入申请原因，最多200字"/><a-select v-else-if="f.type==='multi'" v-model:value="form[f.key]" mode="multiple" :max-tag-count="'responsive'" :options="f.options.map(x=>({value:x,label:x}))" :placeholder="'必选，可多选；不限请选「全部」（'+f.label+'）'" style="width:100%"/><a-select v-else-if="f.type==='select'" v-model:value="form[f.key]" :disabled="disabled(f.key)" allow-clear show-search :options="f.options.map(x=>({value:x,label:x+(whNames[x]?' '+whNames[x]:'' )}))" @change="f.key==='buildType'?buildTypeChange():['type','effectiveSource'].includes(f.key)?typeChange():null" :placeholder="'请选择'+f.label"/><a-input-number v-else-if="f.type==='number'" v-model:value="form[f.key]" :disabled="disabled(f.key)" style="width:100%" :placeholder="'请输入'+f.label"/><a-input v-else v-model:value="form[f.key]" :type="f.type==='date'?'date':'text'" :disabled="disabled(f.key)" :placeholder="'请输入'+f.label"/></label></div>
    <template v-if="batch"><a-button @click="makePreview" style="margin:12px 0">预览组合</a-button><div v-for="(r,i) in preview" :key="r.part+r.wh" class="strategy-history">{{r.part}} {{r.partName}} — {{r.wh}} {{r.whName}}<a style="float:right" @click="preview.splice(i,1)">移除</a></div><small>按当前公共参数保存预览中保留的组合；重复配置将阻止整批保存。</small></template>
    <a-alert v-if="key==='increase'" type="info" message="保存的是本次申请，审批中不改变当前生效配置。计划员经计划经理、库存控制高级经理审批；计划经理直接提交库存控制高级经理。审批通过且到达申请生效日期后，才按申请有效期使用。" style="margin-top:16px"/>
   </template><div class="strategy-modal-footer"><a-button @click="modal=false">{{['detail','logs'].includes(mode)?'关闭':'取消'}}</a-button><a-button v-if="!['detail','logs'].includes(mode)" type="primary" @click="save">确定</a-button></div>
  </a-modal>
  <a-modal v-model:open="deleteOpen" title="删除本地配置" @ok="remove" ok-text="删除" cancel-text="取消"><p>将删除所选 {{selected.length}} 条本地演示配置，完成后可撤销本次删除。</p></a-modal>
  <a-modal v-model:open="actionOpen" :title="actionName+' · 增储天数'" @ok="performAction" ok-text="确认操作" cancel-text="取消"><a-alert v-if="noticeType==='error'&&notice" type="error" :message="notice" style="margin-bottom:12px"/><p>只处理已选记录，按当前审批状态执行操作；不同状态混选或不符合操作要求时整批不执行。</p><a-textarea v-model:value="actionReason" :rows="3" :placeholder="actionName==='驳回'?'请填写驳回原因（必填）':'操作说明（可选）'"/></a-modal>
  <a-modal v-model:open="importOpen" :title="'导入 · '+schema.title" :width="850" :footer="null"><p>使用模板字段导入 CSV；只新增配置，不覆盖已有维度。增储天数统一导入为待审批。</p><a-button @click="template">下载模板</a-button><input type="file" accept=".csv,text/csv" @change="upload" style="margin-left:16px"/><a-textarea v-model:value="importText" :rows="8" placeholder="选择CSV文件，或在此粘贴带表头的CSV内容" style="margin-top:16px"/><a-alert v-if="importErrors.length" type="error" :message="importErrors.join('；')" style="margin-top:12px"/><a-alert v-else-if="importChecked" type="success" :message="'校验通过，共'+importRows.length+'条；点击确认后写入本地。'" style="margin-top:12px"/><div class="strategy-modal-footer"><a-button @click="importOpen=false">取消</a-button><a-button @click="checkImport">解析校验</a-button><a-button type="primary" :disabled="!importChecked||!!importErrors.length||!importRows.length" @click="commitImport">确认导入</a-button></div></a-modal>
  <a-modal v-model:open="batchModalOpen" :title="batchModalField?('批量录入 · '+batchModalField.label):'批量录入'" :width="440" :footer="null" :mask-closable="false"><div v-if="batchModalField"><div style="font-size:12px;color:#8c8c8c;margin-bottom:6px">支持换行、逗号、分号、Tab 分隔符粘贴，最多 1000 个，共识别 <b style="color:#1677ff">{{ batchModalTokens }}</b> 个</div><a-textarea v-model:value="batchModalValue" class="batch-modal-textarea" placeholder="每行一个或用逗号/分号/Tab分隔，支持批量粘贴，最多 1000 个" allow-clear/><div style="display:flex;gap:10px;justify-content:flex-end;margin-top:14px;padding-top:12px;border-top:1px solid #f0f0f0"><a-button @click="clearBatchModal">清空</a-button><a-button @click="batchModalOpen=false">取消</a-button><a-button type="primary" @click="commitBatchModal">确定（已录入 {{ batchModalTokens }} 个）</a-button></div></div></a-modal>
 </section>`};
})(typeof window!=='undefined'?window:{});
