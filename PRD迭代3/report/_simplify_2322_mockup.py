# -*- coding: utf-8 -*-
"""迭代8 2.3.2.2 生成预计划：设计稿简化
- 顶部两条 alert 合并为一行，简化文案，补「找不到可采购件按当前件」
- 表格无拦截条件/兜底方案两列（保持）
- 移除兜底留痕：计算策略、计算详情、生成成功提示、种子数据
"""
p = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
b = open(p, 'rb').read()
assert b.startswith(b'\xef\xbb\xbf'), 'missing BOM'
s = b[3:].decode('utf-8')


def rep(old, new, tag):
    global s
    o = old.replace('\n', '\r\n')
    n = new.replace('\n', '\r\n')
    assert s.count(o) == 1, (tag, s.count(o), old[:90])
    s = s.replace(o, n)
    print('OK', tag)


# 1) 顶部两条 alert → 一条
rep("""                <a-alert type="warning" show-icon style="margin-bottom:12px;" :message="fcPreIgnoreMsg"/>
                <a-alert type="info" show-icon style="margin-bottom:12px;"
                  :message="fcPreDesc + '。生成时将同时产出两份预计划：① 按 10 年全周期生成的预计划；② 按 EOP 年份买断生成的预计划（买断区间为计划生成当年 ~ 停产年+9）。下方按配件维度逐年展示 10 年预测值，末列为 10 年预测合计；预计划仅用于供应商数据同步，不实际生成采购 / 调拨计划，不进入审批与执行流程。'"/>
""", """                <a-alert type="info" show-icon style="margin-bottom:12px;" :message="fcPreIgnoreMsg"/>
""", 'merge alerts')

# 2) 提示文案：一行、简化、补新口径
rep("""    const fcPreIgnoreMsg = computed(()=> {
      const rows = fcPreGenSelRows.value;
      const mq = rows.filter(function(r){ return r.moqMissing; }).length;
      const ur = rows.filter(function(r){ return r.unrounded; }).length;
      return '生成预计划不校验原采购计划拦截条件（仅「已审批」配件可生成的前置不变）：取不到 MOQ 的配件按 MOQ＝1 计算，预测未圆整的按批量圆整规则圆整后照常计算。本次共 '+rows.length+' 个配件'+(mq?'，其中 '+mq+' 个 MOQ 按 1 处理':'')+(ur?'、'+ur+' 个预测自动圆整':'')+'。';
    });
""", """    const fcPreIgnoreMsg = '生成预计划不做拦截校验、直接生成：预测未圆整由系统自动按批量圆整规则圆整，找不到可采购件按当前件采购，取不到 MOQ 按 1 计算，其余拦截条件跳过；预计划不进入审批与执行。';
""", 'simplify msg')

# 3) 兜底注释与命中高亮
rep("""    /* 预计划兜底（PRD 2.4.4）：不校验采购计划拦截条件；
       核心只有两条：① 取不到 MOQ → MOQ 按 1 计算；② 预测未圆整 → 按批量圆整规则圆整 */
""", """    /* 生成预计划（PRD 2.3.2.2）：不做拦截校验直接生成，不留痕；
       取不到 MOQ 按 1、预测未圆整按批量圆整规则圆整 */
""", 'comment')
rep("      return rec.hit ? 'fc-pre-hit-row' : '';", "      return '';", 'no hit highlight')

# 4) 生成逻辑：去掉统计与兜底说明
rep("""      let sum = 0, mqN = 0, urN = 0;
      sel.forEach(function(r,idx){
        const fb = fcPreFallback(r);
        const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(r[k])||0)));
        const total = fcLongKeys.reduce((a,k)=> a+raw[k],0);
        sum += total;
        if(fb.moqMissing) mqN++;
        if(fb.unrounded) urN++;
""", """      let sum = 0;
      sel.forEach(function(r,idx){
        const fb = fcPreFallback(r);
        const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(r[k])||0)));
        const total = fcLongKeys.reduce((a,k)=> a+raw[k],0);
        sum += total;
""", 'no counters')
rep("""        const fbNote = fb.note;
        const strategy = c.calc_strategy==='—' ? (fbNote ? '兜底：'+fbNote : '—') : (c.calc_strategy + (fbNote ? '；兜底：'+fbNote : ''));
""", """        const strategy = c.calc_strategy;
""", 'no strategy note')
rep("""          fallback_note: fbNote,
""", """          fallback_note: '',
""", 'no gen fallback')
rep("""      antd.message.success('已生成 '+sel.length+' 条预计划（合计 '+sum+'）'+(mqN||urN?'，其中 MOQ 按 1 处理 '+mqN+' 个、预测自动圆整 '+urN+' 个':'')+'，仅供供应商数据同步，不生成实际计划');
""", """      antd.message.success('已生成 '+sel.length+' 条预计划（合计 '+sum+'），仅供供应商数据同步，不生成实际计划');
""", 'no success summary')

# 5) 种子数据留痕清理
rep("""    const fbNote = i%6===1 ? 'MOQ 未维护，按 1 处理' : (i%6===4 ? '预期库存缺失，按 0 扣减' : '');
    const fbCond = i%6===1 ? 'MOQ 未维护' : (i%6===4 ? '缺预期库存数据' : '');
""", '', 'seed remove vars')
rep("""      calc_strategy: c.calc_strategy + (fbNote ? (c.calc_strategy==='—' ? '兜底：' : '；兜底：') + fbNote : ''),
""", """      calc_strategy: c.calc_strategy,
""", 'seed strategy')
rep("""      intercept_cond: fbCond, fallback_note: fbNote,
""", """      intercept_cond: '', fallback_note: '',
""", 'seed fallback')

# 6) 计算详情弹窗兜底 alert 删除
rep("""        <a-alert v-if="preDetailRow.fallback_note" type="warning" show-icon style="margin-bottom:12px;" :message="'兜底说明：' + preDetailRow.fallback_note + '（按兜底规则处理后代入预计划计算）'"/>
""", '', 'detail alert')

out = b'\xef\xbb\xbf' + s.encode('utf-8')
open(p, 'wb').write(out)
print('written', len(out), 'crlf', out.count(b'\r\n'), 'lf', out.count(b'\n'))
