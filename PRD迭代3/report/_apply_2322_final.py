# -*- coding: utf-8 -*-
"""迭代8 2.3.2.2 生成预计划最终调整：
1) 「生成预计划」按钮改用批量圆整的范围逻辑：有勾选→仅勾选，无勾选→当前页签+查询条件下全部已审批零件；
   合并去掉「全量生成预计划」按钮；无数据时置灰并 tooltip 提示。
2) 顶部提示文案改为概括：同时生成 10 年全周期预计划与按 EOP 年份的预计划；无需拦截校验，直接生成。
"""
P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
b = open(P, 'rb').read()
assert b.startswith(b'\xef\xbb\xbf'), 'missing BOM'
s = b[3:].decode('utf-8')


def rep(old, new, tag):
    global s
    o = old.replace('\n', '\r\n')
    n = new.replace('\n', '\r\n')
    assert s.count(o) == 1, (tag, s.count(o), old[:100])
    s = s.replace(o, n)
    print('OK', tag)


# 1) 按钮：合并为一个按钮，范围逻辑同批量圆整
rep("""                <a-button v-if="activeMenu==='fc-long' && fcLongTab==='已审批'" :disabled="!fcLongSelApproved" @click="fcLongPreAll=false;fcPreOpen=true;fcPreDone=false" title="须所选配件均审批通过；预计划仅供供应商数据同步，不生成实际计划">生成预计划</a-button>
                <a-button v-if="activeMenu==='fc-long' && fcLongTab==='已审批'" @click="fcLongPreAll=true;fcPreOpen=true;fcPreDone=false" title="无需勾选，直接对全部已审批零件生成预计划">全量生成预计划</a-button>
""", """                <a-tooltip v-if="activeMenu==='fc-long' && fcLongTab==='已审批'" :title="fcPreBtnTitle">
                  <span style="display:inline-block;"><a-button :disabled="!fcPreBatchTargets.length" @click="fcPreOpen=true;fcPreDone=false">生成预计划</a-button></span>
                </a-tooltip>
""", 'button merge')

# 2) 弹窗模板：去 fcLongPreAll 分支
rep("""            <a-modal v-model:open="fcPreOpen" :title="(fcLongPreAll?'全量生成预计划':'生成预计划') + ' · 长周期预测报表'" :width="1200" :footer="null" :mask-closable="false">
""", """            <a-modal v-model:open="fcPreOpen" title="生成预计划 · 长周期预测报表" :width="1200" :footer="null" :mask-closable="false">
""", 'modal title')
rep("""                  :locale="{emptyText: fcLongPreAll?'暂无已审批通过的配件可生成预计划':'请先在长周期预测报表中勾选已审批通过的配件'}"/>
""", """                  :locale="{emptyText: '当前查询条件下无可生成预计划的已审批配件'}"/>
""", 'modal empty')
rep("""                  <a-button @click="fcPreOpen=false;fcLongPreAll=false">取 消</a-button>
                  <a-button type="primary" @click="fcPreGenerate">{{ fcLongPreAll?'全量生成预计划':'生成预计划' }}</a-button>
""", """                  <a-button @click="fcPreOpen=false">取 消</a-button>
                  <a-button type="primary" @click="fcPreGenerate">生成预计划</a-button>
""", 'modal footer')
rep("""                  <a-button type="primary" @click="fcPreOpen=false;fcLongPreAll=false">完 成</a-button>
""", """                  <a-button type="primary" @click="fcPreOpen=false">完 成</a-button>
""", 'modal done footer')

# 3) 生成范围计算：同批量圆整
rep("""    /* 预计划：仅同步供应商数据，不实际生成计划，写入 fcPrePlanData
       生成范围拆为「生成预计划」（须勾选、仅生成选中）与「全量生成预计划」（无需勾选、生成全部已审批），与全量审批同构 */
    const fcPreOpen = ref(false);
    const fcPreDone = ref(false);
    const fcLongPreAll = ref(false); // true=全量生成预计划（全部已审批）；false=仅生成勾选零件
    const fcLongApprovedRows = computed(()=> fcLongData.filter(r=> r.app_status==='审批通过'));
    const fcPreTargets = computed(()=> fcLongPreAll.value
      ? fcLongApprovedRows.value
      : fcLongSelRows.value.filter(r=> r.app_status==='审批通过'));
    const fcPreDesc = computed(()=> fcLongPreAll.value
      ? ('无需勾选，将对全部已审批的 '+fcPreTargets.value.length+' 个配件生成预计划')
      : ('已选择 '+fcPreTargets.value.length+' 个配件（须均已审批通过）'));
""", """    /* 预计划：仅同步供应商数据，不实际生成计划，写入 fcPrePlanData
       生成范围同「批量圆整」（PRD 2.3.2.2 / 2.4.2）：有勾选→仅勾选零件，无勾选→当前页签+查询条件下全部已审批零件 */
    const fcPreOpen = ref(false);
    const fcPreDone = ref(false);
    const fcPreBatchTargets = computed(()=>{
      const src = fcLongSel.value.length ? fcLongSelRows.value : (pageDefs['fc-long'] ? genFiltered.value : []);
      return src.filter(r=> r.app_status==='审批通过');
    });
    const fcPreTargets = fcPreBatchTargets;
    const fcPreBtnTitle = computed(()=> fcPreBatchTargets.value.length === 0
      ? '当前查询条件下无可生成预计划的零件'
      : (fcLongSel.value.length ? ('仅对已勾选的 '+fcPreBatchTargets.value.length+' 个已审批零件生成预计划') : '未勾选零件：对当前查询条件下全部已审批零件生成预计划'));
""", 'targets')

# 4) 顶部提示文案：概括用途与免拦截，不罗列细节
rep("""    const fcPreIgnoreMsg = '生成预计划无需拦截校验、直接生成；未圆整自动圆整、无可采购件按当前件、无 MOQ 按 1、其余跳过，不进入审批执行。';
""", """    const fcPreIgnoreMsg = '本次将同时生成 10 年全周期预计划与按 EOP 年份的预计划；预计划无需拦截校验，直接生成。';
""", 'alert msg')

# 5) 生成时空数据提示
rep("""      if(!sel.length){ antd.message.warning(fcLongPreAll.value?'暂无已审批通过的配件可生成预计划':'请先勾选已审批通过的配件生成预计划'); return; }
""", """      if(!sel.length){ antd.message.warning('当前查询条件下无可生成预计划的零件'); return; }
""", 'empty warn')

# 6) setup return
rep("""      fcPreOpen, fcPreDone, fcPreGenerate, fcPrePlanData, fcLongPreAll, fcLongApprovedRows, fcPreTargets, fcPreDesc,
      fcPreGenCols, fcPreGenRows, fcPreGenRowClass, fcPreIgnoreMsg,
""", """      fcPreOpen, fcPreDone, fcPreGenerate, fcPrePlanData, fcPreTargets, fcPreBatchTargets, fcPreBtnTitle,
      fcPreGenCols, fcPreGenRows, fcPreGenRowClass, fcPreIgnoreMsg,
""", 'setup return')

for dead in ['fcLongPreAll', 'fcLongApprovedRows', 'fcPreDesc']:
    assert dead not in s, 'dead ref left: ' + dead

out = b'\xef\xbb\xbf' + s.encode('utf-8')
open(P, 'wb').write(out)
print('written', len(out), 'crlf', out.count(b'\r\n'), 'lf', out.count(b'\n'))
