# -*- coding: utf-8 -*-
"""按 PRD 2.4.4 简化思路收敛设计稿：
- 去掉「命中拦截条件 / 兜底方案」两列与 20 项拦截清单
- 仅保留：取不到 MOQ 按 1 计算；预测未圆整按批量圆整规则圆整
"""
import io, re

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
raw = open(P, 'rb').read()
assert raw.startswith(b'\xef\xbb\xbf')
s = raw[3:].decode('utf-8')
assert '\r\n' in s


def rep(old, new, n=1):
    global s
    o = old.replace('\r\n', '\n').replace('\n', '\r\n')
    nw = new.replace('\r\n', '\n').replace('\n', '\r\n')
    cnt = s.count(o)
    assert cnt == n, (cnt, old[:80])
    s = s.replace(o, nw)


# A. 兜底逻辑：只保留 MOQ 兜底 + 预测未圆整
i = s.find('    /* 预计划兜底（PRD 2.4.4.1）')
j = s.find('    /* 生成预计划弹窗明细：')
assert i > 0 and j > i
new_block = """    /* 预计划兜底（PRD 2.4.4）：不校验采购计划拦截条件；
       核心只有两条：① 取不到 MOQ → MOQ 按 1 计算；② 预测未圆整 → 按批量圆整规则圆整 */
    function fcPreFallback(r){
      const code = String(r.part_code || ''); let h = 7;
      for(let i=0;i<code.length;i++) h = (h*31 + code.charCodeAt(i)) % 100003;
      const moqMissing = (h % 9 === 4);
      const unrounded = (h % 4 === 1);
      const notes = [];
      if(moqMissing) notes.push('MOQ 未维护，按 1 处理');
      if(unrounded) notes.push('预测未圆整，按批量圆整规则取整');
      return { moqMissing:moqMissing, unrounded:unrounded, note: notes.join('；') };
    }
"""
s = s[:i] + new_block.replace('\n', '\r\n') + s[j:]

# B. 列定义去掉两列
rep("""        { title:'买断区间', dataIndex:'buyout_interval', width:110 },
        { title:'命中拦截条件', dataIndex:'intercepts', key:'intercepts', width:168 },
        { title:'兜底方案', dataIndex:'fallback', key:'fallback', width:230 },
""", """        { title:'买断区间', dataIndex:'buyout_interval', width:110 },
""")
rep("    /* 生成预计划弹窗明细：配件 × 10 年预测值 + 命中拦截条件及兜底方案，末列合计、末行汇总 */",
    "    /* 生成预计划弹窗明细：配件 × 10 年预测值，末列合计、末行汇总（不再罗列拦截条件） */")

# C. 明细行兜底信息
rep("""      const hits = fcPreIntercepts(r);
      row.hit = hits.length > 0;
      row.intercepts = hits.length ? hits.map(function(x){ return x.cond; }).join('、') : '—';
      row.fallback = hits.length ? hits.map(function(x){ return x.plan; }).join('；') : '—';
""", """      const fb = fcPreFallback(r);
      row.hit = !!fb.note;
      row.moqMissing = fb.moqMissing;
      row.unrounded = fb.unrounded;
      row.fbNote = fb.note;
""")

# D. 顶部提示
rep("""    const fcPreIgnoreMsg = computed(()=> '已无视原采购计划拦截条件：仅「已审批」配件可生成的前置不变；命中的拦截条件不阻断生成，按兜底方案处理后照常算出计划数量与第 1～10 年预计划预测值。本次 '+fcPreGenSelRows.value.length+' 个配件中命中拦截 '+fcPreHitCount.value+' 个，未命中显示「—」。');
""", """    const fcPreIgnoreMsg = computed(()=> {
      const rows = fcPreGenSelRows.value;
      const mq = rows.filter(function(r){ return r.moqMissing; }).length;
      const ur = rows.filter(function(r){ return r.unrounded; }).length;
      return '生成预计划不校验原采购计划拦截条件（仅「已审批」配件可生成的前置不变）：取不到 MOQ 的配件按 MOQ＝1 计算，预测未圆整的按批量圆整规则圆整后照常计算。本次共 '+rows.length+' 个配件'+(mq?'，其中 '+mq+' 个 MOQ 按 1 处理':'')+(ur?'、'+ur+' 个预测自动圆整':'')+'。';
    });
""")

# E. 合计行去掉拦截字段
rep("""      const t = { id:'__PRE_TOTAL__', part_code:'合计', part_name:'共 '+rows.length+' 个配件', eop_year:'', buyout_interval:'',
        intercepts: fcPreHitCount.value ? ('命中 '+fcPreHitCount.value+' 个') : '—', fallback:'' };
""", """      const t = { id:'__PRE_TOTAL__', part_code:'合计', part_name:'共 '+rows.length+' 个配件', eop_year:'', buyout_interval:'', fbNote:'' };
""")

# F. 生成逻辑
i = s.find('    function fcPreGenerate(){')
j = s.find('    function fcSavePred(){')
assert i > 0 and j > i
new_gen = """    function fcPreGenerate(){
      const sel = fcPreTargets.value;
      if(!sel.length){ antd.message.warning(fcLongPreAll.value?'暂无已审批通过的配件可生成预计划':'请先勾选已审批通过的配件生成预计划'); return; }
      fcPrePlanData.length = 0;
      let sum = 0, mqN = 0, urN = 0;
      sel.forEach(function(r,idx){
        const fb = fcPreFallback(r);
        const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(r[k])||0)));
        const total = fcLongKeys.reduce((a,k)=> a+raw[k],0);
        sum += total;
        if(fb.moqMissing) mqN++;
        if(fb.unrounded) urN++;
        const stock = Math.round(rnd()*Math.max(1,total)*0.45);
        const moq = fb.moqMissing ? 1 : [20,50,80,100][idx%4];
        const c = fcPreCalc(raw, stock, moq);
        const fbNote = fb.note;
        const strategy = c.calc_strategy==='—' ? (fbNote ? '兜底：'+fbNote : '—') : (c.calc_strategy + (fbNote ? '；兜底：'+fbNote : ''));
        const supplierName = (supplierData[idx % supplierData.length]||{}).supplier_name || '—';
        fcPrePlanData.push(Object.assign({
          id:'PRE'+Date.now()+'_'+idx, data_date:polNow().slice(0,10),
          part_code:r.part_code, part_name:r.part_name, base:r.base,
          planner: r.planner, abc:r.abc, stopped:r.stopped,
          eop_year:r.eop_year || fcEopYear(r.part_code, r.stopped),
          purch_org: r.purch_org || fcPurchOrg(r.part_code),
          life_demand:total, expected_stock:stock,
          open_po_qty:c.open_po_qty, available_qty:c.available_qty, asn_qty:c.asn_qty, in_transit_qty:c.in_transit_qty, bo_qty:c.bo_qty,
          deducted_qty:c.deducted_qty, moq:moq, plan_qty:c.plan_qty, diff_qty:c.diff_qty, calc_strategy:strategy,
          intercept_cond: '',
          fallback_note: fbNote,
          calcRaw:raw, calcStep:c.step,
          supplier:supplierName,
          bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',
          reg_date:'', reg_reason:'',
        }, c.final));
      });
      fcPreDone.value = true;
      antd.message.success('已生成 '+sel.length+' 条预计划（合计 '+sum+'）'+(mqN||urN?'，其中 MOQ 按 1 处理 '+mqN+' 个、预测自动圆整 '+urN+' 个':'')+'，仅供供应商数据同步，不生成实际计划');
    }
"""
s = s[:i] + new_gen.replace('\n', '\r\n') + s[j:]

# G. 弹窗模板：去掉拦截/兜底列的自定义单元格，表格自闭合
rep("""                <a-table :columns="fcPreGenCols" :data-source="fcPreGenRows" row-key="id"
                  :pagination="false" size="small" bordered :row-class-name="fcPreGenRowClass"
                  :scroll="{ x: 1386, y: 360 }"
                  :locale="{emptyText: fcLongPreAll?'暂无已审批通过的配件可生成预计划':'请先在长周期预测报表中勾选已审批通过的配件'}">
                  <template #bodyCell="{ column, record }">
                    <template v-if="column.key==='intercepts'">
                      <span :style="{color: record.intercepts==='—' ? '#bfbfbf' : '#d46b08', fontWeight: record.intercepts==='—' ? 400 : 600}">{{ record.intercepts }}</span>
                    </template>
                    <template v-else-if="column.key==='fallback'">
                      <span :style="{color: record.fallback==='—' ? '#bfbfbf' : '#595959'}">{{ record.fallback }}</span>
                    </template>
                  </template>
                </a-table>""", """                <a-table :columns="fcPreGenCols" :data-source="fcPreGenRows" row-key="id"
                  :pagination="false" size="small" bordered :row-class-name="fcPreGenRowClass"
                  :scroll="{ x: 1352, y: 360 }"
                  :locale="{emptyText: fcLongPreAll?'暂无已审批通过的配件可生成预计划':'请先在长周期预测报表中勾选已审批通过的配件'}"/>""")

# H. 计算详情兜底提示精简
rep("""<a-alert v-if="preDetailRow.fallback_note" type="warning" show-icon style="margin-bottom:12px;" :message="'兜底说明：' + preDetailRow.fallback_note + '（命中原采购计划拦截条件，已按兜底方案处理后代入预计划计算）'"/>""",
    """<a-alert v-if="preDetailRow.fallback_note" type="warning" show-icon style="margin-bottom:12px;" :message="'兜底说明：' + preDetailRow.fallback_note + '（按兜底规则处理后代入预计划计算）'"/>""")

out = b'\xef\xbb\xbf' + s.encode('utf-8')
open(P, 'wb').write(out)
print('patched len', len(out), 'crlf', out.count(b'\r\n'), 'lf', out.count(b'\n'))
for kw in ['命中拦截', '兜底方案', 'fcPreIntercepts', 'FC_PRE_FALLBACKS', "key:'intercepts'", "record.intercepts"]:
    print(kw, s.count(kw))
