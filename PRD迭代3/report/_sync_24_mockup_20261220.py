# -*- coding: utf-8 -*-
"""同步迭代8 2.4.2~2.4.4 到前端设计稿：批量圆整范围、采购组织筛选、生成预计划无视拦截+兜底"""
import io, sys

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
s = io.open(P, encoding='utf-8').read()
n0 = len(s)
cnt = 0


def rep(old, new, must=1):
    global s, cnt
    got = s.count(old)
    if got != must:
        print('MISMATCH count=%d (expect %d): %r' % (got, must, old[:90]))
        sys.exit(1)
    s = s.replace(old, new)
    cnt += 1
    print('ok #%d %r' % (cnt, old[:60].replace('\n', ' ')))


# ---------- CSS ----------
rep(".fc-bridge-total-row>td{background:#fafafa !important;font-weight:600;border-top:1px solid #d9d9d9;}",
    ".fc-bridge-total-row>td{background:#fafafa !important;font-weight:600;border-top:1px solid #d9d9d9;}\n  .fc-pre-hit-row>td{background:#fffbe6 !important;}")

# ---------- 2.4.3 采购组织：常量 + 派生 ----------
rep("const fcPlanners = ['张明','李强','王芳','赵磊','陈晨','周颖'];",
    "const fcPlanners = ['张明','李强','王芳','赵磊','陈晨','周颖'];\n"
    "// 采购组织：取配件主数据.采购组织去重值（PRD 2.4.3）\n"
    "const fcPurchOrgs = ['CJLR','JLRC'];\n"
    "function fcPurchOrg(code){\n"
    "  const t = String(code || ''); let h = 5381;\n"
    "  for(let i=0;i<t.length;i++) h = ((h*33) ^ t.charCodeAt(i)) >>> 0;\n"
    "  return fcPurchOrgs[h % fcPurchOrgs.length];\n"
    "}")

rep("    vehicle:vehicle||'-', stopped:stopped||'否', abc:abc||'-', sparse,",
    "    vehicle:vehicle||'-', stopped:stopped||'否', abc:abc||'-', sparse, purch_org:fcPurchOrg(code),")

rep("""  { key:'rounded', label:'是否取整', type:'select', field:'rounded', options:[{value:'是',label:'是'},{value:'否',label:'否'}] },
];""",
    """  { key:'rounded', label:'是否取整', type:'select', field:'rounded', options:[{value:'是',label:'是'},{value:'否',label:'否'}] },
  { key:'purch_org', label:'采购组织', type:'select', field:'purch_org', options:fcPurchOrgs.map(v=>({ value:v, label:v })) },
];""")

rep("""          { key:'supplier', label:'供应商', type:'input', w:140 },
          { key:'reg_date', label:'登记日期', type:'daterange', w:240 },""",
    """          { key:'supplier', label:'供应商', type:'input', w:140 },
          { key:'purch_org', label:'采购组织', type:'select', w:120, options:fcPurchOrgs },
          { key:'reg_date', label:'登记日期', type:'daterange', w:240 },""")

# 预计划行采购组织筛选：daterange 半开区间（只选开始 / 只选结束）
rep("""          const rv = r[fl.key];
          if(fl.type==='daterange'){
            const span = Array.isArray(v) ? v : [];
            if(!span.length || !span[0] || !span[1]) return true;
            return String(rv||'') >= span[0] && String(rv||'') <= span[1];
          }
          if(rv===undefined || rv===null) return false;""",
    """          const rv = r[fl.key];
          if(fl.type==='daterange'){
            const span = Array.isArray(v) ? v : [];
            const s0 = span[0] || '', s1 = span[1] || '';
            if(!s0 && !s1) return true;
            const sv = rv === undefined || rv === null ? '' : String(rv);
            if(!sv) return false; // 未登记（登记日期为空）不命中任何日期范围
            if(s0 && sv < s0) return false;
            if(s1 && sv > s1) return false;
            return true;
          }
          if(rv===undefined || rv===null) return false;""")

# ---------- 2.4.2 批量圆整 ----------
rep("""                <a-button v-if="activeMenu==='fc-long' || (activeMenu==='fc-long-draft' && draftEnabled.value)" :disabled="!fcBatchSelIds.length" @click="fcLongBatchM.open=true">批量圆整（{{ fcBatchSelIds.length }}）</a-button>""",
    """                <a-button v-if="activeMenu==='fc-long' || (activeMenu==='fc-long-draft' && draftEnabled.value)" :disabled="!fcLongBatchTargets.length" :title="fcBatchBtnTitle" @click="fcLongBatchM.open=true">批量圆整{{ fcBatchHasSel ? '（' + fcBatchSelIds.length + '）' : '' }}</a-button>""")

rep("""            <a-modal v-model:open="fcLongBatchM.open" title="批量调整" :width="580" :footer="null" :mask-closable="false">
              <div style="margin-bottom:14px;color:#595959;font-size:13px;line-height:1.7;">
                本次共选中 <b style="color:#1677ff;">{{ fcLongBatchTargets.length }}</b> 个配件。
              </div>""",
    """            <a-modal v-model:open="fcLongBatchM.open" title="批量圆整 · 稀疏件圆整策略" :width="580" :footer="null" :mask-closable="false">
              <div style="margin-bottom:14px;color:#595959;font-size:13px;line-height:1.7;">
                <template v-if="fcBatchHasSel">已选 <b style="color:#1677ff;">{{ fcLongBatchTargets.length }}</b> 个零件：本次仅对已勾选的零件执行批量圆整。</template>
                <template v-else>未勾选零件：当前查询条件下共 <b style="color:#1677ff;">{{ fcLongBatchTargets.length }}</b> 个零件，本次对全部执行批量圆整（不受分页与当前页影响）。</template>
              </div>""")

rep("""    /* 批量圆整范围固定为「当前勾选的行」（范围切换入口已按用户要求下线） */
    const fcLongBatchTargets = computed(()=> fcBatchData.value.filter(r=> fcBatchSelIds.value.indexOf(r.id) >= 0));""",
    """    /* 批量圆整范围（PRD 2.4.2）：
       ① 有勾选零件 → 仅对勾选的零件执行；
       ② 无勾选零件 → 当前页签 + 当前查询条件（已点「搜索」生效）过滤后的全部零件，不受分页与当前页影响 */
    const fcBatchHasSel = computed(()=> fcBatchSelIds.value.length > 0);
    const fcLongBatchTargets = computed(()=>{
      if(fcBatchHasSel.value) return fcBatchData.value.filter(r=> fcBatchSelIds.value.indexOf(r.id) >= 0);
      return pageDefs[activeMenu.value] ? genFiltered.value : [];
    });
    const fcBatchBtnTitle = computed(()=> fcLongBatchTargets.value.length === 0
      ? '当前查询条件下无可圆整零件'
      : (fcBatchHasSel.value ? ('仅对已勾选的 ' + fcBatchSelIds.value.length + ' 个零件执行批量圆整') : '未勾选零件：对当前查询条件下全部零件执行批量圆整'));""")

rep("""      if(!targets.length){
        antd.message.warning('请先勾选需要调整的配件');
        return;
      }""",
    """      if(!targets.length){
        antd.message.warning('当前查询条件下无可圆整零件');
        return;
      }""")

rep("""        antd.message.warning('所选配件结果已为整数、无需圆整：' + intParts.slice(0,8).join('、')""",
    """        antd.message.warning('以下配件结果已为整数、无需圆整：' + intParts.slice(0,8).join('、')""")

# ---------- 2.4.4 生成预计划无视拦截条件 ----------
rep("""                <a-alert type="info" show-icon style="margin-bottom:12px;"
                  :message="fcPreDesc + '。生成时将同时产出两份预计划：""",
    """                <a-alert type="warning" show-icon style="margin-bottom:12px;" :message="fcPreIgnoreMsg"/>
                <a-alert type="info" show-icon style="margin-bottom:12px;"
                  :message="fcPreDesc + '。生成时将同时产出两份预计划：""")

rep("""                  :locale="{emptyText: fcLongPreAll?'暂无已审批通过的配件可生成预计划':'请先在长周期预测报表中勾选已审批通过的配件'}"/>""",
    """                  :locale="{emptyText: fcLongPreAll?'暂无已审批通过的配件可生成预计划':'请先在长周期预测报表中勾选已审批通过的配件'}">
                  <template #bodyCell="{ column, record }">
                    <template v-if="column.key==='intercepts'">
                      <span :style="{color: record.intercepts==='—' ? '#bfbfbf' : '#d46b08', fontWeight: record.intercepts==='—' ? 400 : 600}">{{ record.intercepts }}</span>
                    </template>
                    <template v-else-if="column.key==='fallback'">
                      <span :style="{color: record.fallback==='—' ? '#bfbfbf' : '#595959'}">{{ record.fallback }}</span>
                    </template>
                  </template>
                </a-table>""")

rep("""    /* 生成预计划弹窗明细：配件 × 10 年预测值，末列合计、末行汇总，与 All Time Buy 计划生成弹窗口径一致 */
    const fcPreGenCols = computed(()=>{
      const cols = [
        { title:'配件号', dataIndex:'part_code', width:150, fixed:'left' },
        { title:'配件名称', dataIndex:'part_name', width:240, ellipsis:true, fixed:'left' },
        { title:'停产时间', dataIndex:'eop_year', width:100, align:'center' },
        { title:'买断区间', dataIndex:'buyout_interval', width:120 },
      ];
      fcBuyoutYears.forEach(function(y){
        cols.push({ title:y, dataIndex:'y'+(fcBuyoutYears.indexOf(y)+1), width:68, align:'right' });
      });
      cols.push({ title:'合计', dataIndex:'total', width:96, align:'right', fixed:'right' });
      return cols;
    });
    const fcPreGenSelRows = computed(()=> fcPreTargets.value.map(function(r){
      const row = { id:r.id, part_code:r.part_code, part_name:r.part_name,
        eop_year:r.eop_year || fcEopYear(r.part_code, r.stopped) };
      row.buyout_interval = poAtbBuyoutInterval(row.eop_year);
      let total = 0;
      fcLongKeys.forEach(function(k){
        const v = Math.max(0, Math.round(Number(r[k])||0));
        row[k] = v; total += v;
      });
      row.total = total;
      return row;
    }));
    const fcPreGenRows = computed(()=>{
      const rows = fcPreGenSelRows.value;
      if(!rows.length) return [];
      const t = { id:'__PRE_TOTAL__', part_code:'合计', part_name:'共 '+rows.length+' 个配件', eop_year:'', buyout_interval:'' };
      let grand = 0;
      fcLongKeys.forEach(function(k){
        let s = 0; rows.forEach(function(r){ s += Number(r[k])||0; });
        t[k] = s; grand += s;
      });
      t.total = grand;
      return rows.concat([t]);
    });
    function fcPreGenRowClass(rec){ return rec.id === '__PRE_TOTAL__' ? 'fc-bridge-total-row' : ''; }
    function fcPreGenerate(){
      const sel = fcPreTargets.value;
      if(!sel.length){ antd.message.warning(fcLongPreAll.value?'暂无已审批通过的配件可生成预计划':'请先勾选已审批通过的配件生成预计划'); return; }
      fcPrePlanData.length = 0;
      let sum = 0;
      sel.forEach(function(r,idx){
        const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(r[k])||0)));
        const total = fcLongKeys.reduce((a,k)=> a+raw[k],0);
        sum += total;
        const stock = Math.round(rnd()*Math.max(1,total)*0.45);
        const moq = [20,50,80,100][idx%4];
        const c = fcPreCalc(raw, stock, moq);
        fcPrePlanData.push(Object.assign({
          id:'PRE'+Date.now()+'_'+idx, data_date:polNow().slice(0,10),
          part_code:r.part_code, part_name:r.part_name, base:r.base,
          planner:r.planner, abc:r.abc, stopped:r.stopped,
          eop_year:r.eop_year || fcEopYear(r.part_code, r.stopped),
          life_demand:total, expected_stock:stock,
          open_po_qty:c.open_po_qty, available_qty:c.available_qty, asn_qty:c.asn_qty, in_transit_qty:c.in_transit_qty, bo_qty:c.bo_qty,
          deducted_qty:c.deducted_qty, moq:moq, plan_qty:c.plan_qty, diff_qty:c.diff_qty, calc_strategy:c.calc_strategy,
          calcRaw:raw, calcStep:c.step,
          supplier:(supplierData[idx % supplierData.length]||{}).supplier_name || '—',
          bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',
          reg_date:'', reg_reason:'',
        }, c.final));
      });
      fcPreDone.value = true;
      antd.message.success('已生成 '+sel.length+' 条预计划（合计 '+sum+'），仅供供应商数据同步，不生成实际计划');
    }""",
    """    /* 预计划兜底（PRD 2.4.4.1）：原采购计划拦截条件不再阻断生成，命中项按下表兜底方案处理后照常代入 4.1 预计划计算 */
    const FC_PRE_FALLBACKS = [
      { cond:'采购组织≠CJLR', plan:'采购组织取配件主数据原值，照常计算' },
      { cond:'库存充足', plan:'扣减后合计＝MAX(预测合计−预期库存数量, 0)' },
      { cond:'零件无计划员', plan:'计划员展示「—」，照常计算' },
      { cond:'多供应商', plan:'供应商展示「—」，MOQ 取配件主数据，照常计算' },
      { cond:'未圆整（预测值含小数）', plan:'含小数年份预测值四舍五入取整后代入计算' },
      { cond:'缺预期库存数据', plan:'预期库存按 0 处理，扣减后合计＝预测合计' },
      { cond:'MOQ 未维护', plan:'MOQ 按 1 处理，计划数量＝ROUNDUP(扣减后合计, 0)' },
    ];
    function fcPreIntercepts(r){
      const code = String(r.part_code || ''); let h = 7;
      for(let i=0;i<code.length;i++) h = (h*31 + code.charCodeAt(i)) % 100003;
      const hits = [];
      const add = function(k){ hits.push(FC_PRE_FALLBACKS[k]); };
      if(String(r.purch_org || fcPurchOrg(code))!=='CJLR') add(0);
      if(h % 5 === 0) add(1); else if(h % 7 === 2) add(5);
      if(h % 11 === 3) add(2);
      if(h % 13 === 5) add(3);
      if(h % 4 === 1) add(4);
      if(h % 9 === 4) add(6);
      return hits;
    }
    /* 生成预计划弹窗明细：配件 × 10 年预测值 + 命中拦截条件及兜底方案，末列合计、末行汇总 */
    const fcPreGenCols = computed(()=>{
      const cols = [
        { title:'配件号', dataIndex:'part_code', width:150, fixed:'left' },
        { title:'配件名称', dataIndex:'part_name', width:220, ellipsis:true, fixed:'left' },
        { title:'停产时间', dataIndex:'eop_year', width:96, align:'center' },
        { title:'买断区间', dataIndex:'buyout_interval', width:110 },
        { title:'命中拦截条件', dataIndex:'intercepts', key:'intercepts', width:168 },
        { title:'兜底方案', dataIndex:'fallback', key:'fallback', width:230 },
      ];
      fcBuyoutYears.forEach(function(y){
        cols.push({ title:y, dataIndex:'y'+(fcBuyoutYears.indexOf(y)+1), width:68, align:'right' });
      });
      cols.push({ title:'合计', dataIndex:'total', width:96, align:'right', fixed:'right' });
      return cols;
    });
    const fcPreGenSelRows = computed(()=> fcPreTargets.value.map(function(r){
      const row = { id:r.id, part_code:r.part_code, part_name:r.part_name,
        eop_year:r.eop_year || fcEopYear(r.part_code, r.stopped) };
      row.buyout_interval = poAtbBuyoutInterval(row.eop_year);
      const hits = fcPreIntercepts(r);
      row.hit = hits.length > 0;
      row.intercepts = hits.length ? hits.map(function(x){ return x.cond; }).join('、') : '—';
      row.fallback = hits.length ? hits.map(function(x){ return x.plan; }).join('；') : '—';
      let total = 0;
      fcLongKeys.forEach(function(k){
        const v = Math.max(0, Math.round(Number(r[k])||0));
        row[k] = v; total += v;
      });
      row.total = total;
      return row;
    }));
    const fcPreHitCount = computed(()=> fcPreGenSelRows.value.filter(function(r){ return r.hit; }).length);
    const fcPreIgnoreMsg = computed(()=> '已无视原采购计划拦截条件：仅「已审批」配件可生成的前置不变；命中的拦截条件不阻断生成，按兜底方案处理后照常算出计划数量与第 1～10 年预计划预测值。本次 '+fcPreGenSelRows.value.length+' 个配件中命中拦截 '+fcPreHitCount.value+' 个，未命中显示「—」。');
    const fcPreGenRows = computed(()=>{
      const rows = fcPreGenSelRows.value;
      if(!rows.length) return [];
      const t = { id:'__PRE_TOTAL__', part_code:'合计', part_name:'共 '+rows.length+' 个配件', eop_year:'', buyout_interval:'',
        intercepts: fcPreHitCount.value ? ('命中 '+fcPreHitCount.value+' 个') : '—', fallback:'' };
      let grand = 0;
      fcLongKeys.forEach(function(k){
        let s = 0; rows.forEach(function(r){ s += Number(r[k])||0; });
        t[k] = s; grand += s;
      });
      t.total = grand;
      return rows.concat([t]);
    });
    function fcPreGenRowClass(rec){
      if(rec.id === '__PRE_TOTAL__') return 'fc-bridge-total-row';
      return rec.hit ? 'fc-pre-hit-row' : '';
    }
    function fcPreGenerate(){
      const sel = fcPreTargets.value;
      if(!sel.length){ antd.message.warning(fcLongPreAll.value?'暂无已审批通过的配件可生成预计划':'请先勾选已审批通过的配件生成预计划'); return; }
      fcPrePlanData.length = 0;
      let sum = 0, hitN = 0;
      sel.forEach(function(r,idx){
        const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(r[k])||0)));
        const total = fcLongKeys.reduce((a,k)=> a+raw[k],0);
        sum += total;
        const hits = fcPreIntercepts(r);
        const has = function(c){ return hits.some(function(x){ return x.cond === c; }); };
        if(hits.length) hitN++;
        const missStock = has('缺预期库存数据'), fullStock = has('库存充足');
        const stock = missStock ? 0 : (fullStock ? (total>0 ? Math.ceil(total*1.15) : 0) : Math.round(rnd()*Math.max(1,total)*0.45));
        const moq = has('MOQ 未维护') ? 1 : [20,50,80,100][idx%4];
        const c = fcPreCalc(raw, stock, moq);
        const fbNote = hits.map(function(x){ return x.plan; }).join('；');
        const strategy = c.calc_strategy==='—' ? (fbNote ? '兜底：'+fbNote : '—') : (c.calc_strategy + (fbNote ? '；兜底：'+fbNote : ''));
        const supplierName = has('多供应商') ? '—' : ((supplierData[idx % supplierData.length]||{}).supplier_name || '—');
        fcPrePlanData.push(Object.assign({
          id:'PRE'+Date.now()+'_'+idx, data_date:polNow().slice(0,10),
          part_code:r.part_code, part_name:r.part_name, base:r.base,
          planner: has('零件无计划员') ? '—' : r.planner, abc:r.abc, stopped:r.stopped,
          eop_year:r.eop_year || fcEopYear(r.part_code, r.stopped),
          purch_org: r.purch_org || fcPurchOrg(r.part_code),
          life_demand:total, expected_stock:stock,
          open_po_qty:c.open_po_qty, available_qty:c.available_qty, asn_qty:c.asn_qty, in_transit_qty:c.in_transit_qty, bo_qty:c.bo_qty,
          deducted_qty:c.deducted_qty, moq:moq, plan_qty:c.plan_qty, diff_qty:c.diff_qty, calc_strategy:strategy,
          intercept_cond: hits.length ? hits.map(function(x){ return x.cond; }).join('、') : '',
          fallback_note: fbNote,
          calcRaw:raw, calcStep:c.step,
          supplier:supplierName,
          bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',
          reg_date:'', reg_reason:'',
        }, c.final));
      });
      fcPreDone.value = true;
      antd.message.success('已生成 '+sel.length+' 条预计划（合计 '+sum+'）'+(hitN?'，其中 '+hitN+' 个命中拦截已按兜底方案处理':'')+'，仅供供应商数据同步，不生成实际计划');
    }""")

# 预计划样例数据：补采购组织与兜底留痕
rep("""    const stock = Math.round(rnd()*Math.max(1,life)*0.45);
    const moq = [20,50,80,100][i%4];
    const c = fcPreCalc(raw, stock, moq);""",
    """    const fbNote = i%6===1 ? 'MOQ 未维护，按 1 处理' : (i%6===4 ? '预期库存缺失，按 0 扣减' : '');
    const fbCond = i%6===1 ? 'MOQ 未维护' : (i%6===4 ? '缺预期库存数据' : '');
    const stock = i%6===4 ? 0 : Math.round(rnd()*Math.max(1,life)*0.45);
    const moq = i%6===1 ? 1 : [20,50,80,100][i%4];
    const c = fcPreCalc(raw, stock, moq);""")

rep("""      deducted_qty:c.deducted_qty, moq:moq, plan_qty:c.plan_qty, diff_qty:c.diff_qty, calc_strategy:c.calc_strategy,
      calcRaw:raw, calcStep:c.step,
      supplier:(supplierData[i % supplierData.length]||{}).supplier_name || '—',
      bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',
      reg_date:'2026-11-'+String(10+i%18).padStart(2,'0'), reg_reason:'供应商同步登记',""",
    """      deducted_qty:c.deducted_qty, moq:moq, plan_qty:c.plan_qty, diff_qty:c.diff_qty,
      calc_strategy: c.calc_strategy + (fbNote ? (c.calc_strategy==='—' ? '兜底：' : '；兜底：') + fbNote : ''),
      purch_org: src.purch_org || fcPurchOrg(src.part_code),
      intercept_cond: fbCond, fallback_note: fbNote,
      calcRaw:raw, calcStep:c.step,
      supplier:(supplierData[i % supplierData.length]||{}).supplier_name || '—',
      bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',
      reg_date:'2026-11-'+String(10+i%18).padStart(2,'0'), reg_reason:'供应商同步登记',""")

# 预计划计算详情：兜底说明
rep("""          <a-descriptions-item label="供应商">{{ preDetailRow.supplier }}</a-descriptions-item>
          <a-descriptions-item label="MOQ">{{ preDetailRow.moq }}</a-descriptions-item>""",
    """          <a-descriptions-item label="供应商">{{ preDetailRow.supplier }}</a-descriptions-item>
          <a-descriptions-item label="MOQ">{{ preDetailRow.moq }}</a-descriptions-item>
          <a-descriptions-item v-if="preDetailRow.fallback_note" label="兜底说明" :span="4"><span style="color:#d46b08;font-weight:600;">{{ preDetailRow.fallback_note }}</span>（命中原采购计划拦截条件，已按兜底方案处理后代入预计划计算）</a-descriptions-item>""")

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('DONE edits=%d bytes %d -> %d' % (cnt, n0, len(s)))
