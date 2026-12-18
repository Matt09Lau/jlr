# -*- coding: utf-8 -*-
"""恢复生成计划弹窗 Bridge Buy 的买断年数下拉；默认不选中；选中买断年数后才展示明细数量。"""
import io

FILES = [
    r'D:/数策/捷豹路虎项目/.workbuddy/vendor/template.html',
    r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html',
]

# (old, new, label)
REPS = [
    # 1) a-select 暴露\rho：给下拉加 placeholder，买断周期仅在选中后显示
    (
        '<a-select v-model:value="fcBridgeYearsN" style="width:180px"\n'
        '                        :options="Array.from({length:fcBuyoutYears.length},(_,k)=>k+1).map(n=>({value:n,label:n+\' 年\'}))"/>\n'
        '                      <span style="margin-left:14px;color:#1677ff;font-weight:600;">买断周期：{{ fcBridgeYearRange }}</span>',
        '<a-select v-model:value="fcBridgeYearsN" placeholder="请选择买断年数" style="width:180px"\n'
        '                        :options="Array.from({length:fcBuyoutYears.length},(_,k)=>k+1).map(n=>({value:n,label:n+\' 年\'}))"/>\n'
        '                      <span v-if="fcBridgeYearsN" style="margin-left:14px;color:#1677ff;font-weight:600;">买断周期：{{ fcBridgeYearRange }}</span>',
        'a-select-placeholder',
    ),
    # 2) 明细表：选中买断年数后才展示，未选显示空提示
    (
        '                  <div class="bt-sec-t" style="margin:6px 0 10px;">所选配件明细<span class="bt-sec-sub">仅展示买断年数对应的首年~末年区间；末列与末行为区间合计，末年列头高亮</span></div>\n'
        '                  <a-table :columns="fcBridgeDetailCols" :data-source="fcBridgeDetailRows" row-key="id"\n'
        '                    :pagination="false" size="small" bordered :row-class-name="fcBridgeDetailRowClass"\n'
        '                    :scroll="{ x: fcBridgeScrollX }" :locale="{emptyText:\'请先在长周期预测报表中勾选配件\'}"/>',
        '                  <template v-if="fcBridgeYearsN">\n'
        '                    <div class="bt-sec-t" style="margin:6px 0 10px;">所选配件明细<span class="bt-sec-sub">仅展示买断年数对应的首年~末年区间；末列与末行为区间合计，末年列头高亮</span></div>\n'
        '                    <a-table :columns="fcBridgeDetailCols" :data-source="fcBridgeDetailRows" row-key="id"\n'
        '                      :pagination="false" size="small" bordered :row-class-name="fcBridgeDetailRowClass"\n'
        '                      :scroll="{ x: fcBridgeScrollX }" :locale="{emptyText:\'请先在长周期预测报表中勾选配件\'}"/>\n'
        '                  </template>\n'
        '                  <a-empty v-else description="请先选择买断年数，选中后再展示各年份预测明细" />',
        'detail-table-gated',
    ),
    # 3) 生成按钮：BB 未选买断年数时禁用并提示
    (
        '<a-button type="primary" :disabled="!fcLongSel.length || !fcLongSelApproved || !fcGenPlanType" @click="fcGenPlanConfirm">{{ !fcGenPlanType ? \'请先选择计划类型\' : (fcGenPlanType===\'bb\' ? \'生成 Bridge Buy 计划\' : \'生成 All Time Buy 计划\') }}</a-button>',
        '<a-button type="primary" :disabled="!fcLongSel.length || !fcLongSelApproved || !fcGenPlanType || (fcGenPlanType===\'bb\' && !fcBridgeYearsN)" @click="fcGenPlanConfirm">{{ !fcGenPlanType ? \'请先选择计划类型\' : (fcGenPlanType===\'bb\' ? (fcBridgeYearsN ? \'生成 Bridge Buy 计划\' : \'请先选择买断年数\') : \'生成 All Time Buy 计划\') }}</a-button>',
        'gen-btn-gated',
    ),
    # 4) 打开弹窗时重置买断年数（默认不选中）
    (
        '@click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'\'" title="须所选配件均审批通过后方可生成"',
        '@click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'\';fcBridgeYearsN=null" title="须所选配件均审批通过后方可生成"',
        'reset-on-open',
    ),
    # 5) 默认不选中 + computed 空值防护
    ('const fcBridgeYearsN = ref(1);',
     'const fcBridgeYearsN = ref(null); // 默认不选中买断年数，须操作人员明确选择',
     'years-default-null'),
    (
        'const fcBridgeYear = computed(()=> fcBuyoutYears[Math.min(fcBridgeYearsN.value - 1, fcBuyoutYears.length - 1)]);',
        'const fcBridgeYear = computed(()=> fcBridgeYearsN.value ? fcBuyoutYears[Math.min(fcBridgeYearsN.value - 1, fcBuyoutYears.length - 1)] : \'\');',
        'bridge-year-guard',
    ),
    (
        'const fcBridgeYearRange = computed(()=> fcBuyoutYears[0] + \' ~ \' + fcBridgeYear.value);',
        'const fcBridgeYearRange = computed(()=> fcBridgeYearsN.value ? (fcBuyoutYears[0] + \' ~ \' + fcBridgeYear.value) : \'\');',
        'bridge-range-guard',
    ),
    (
        'const fcBridgeActiveYears = computed(()=> fcBuyoutYears.slice(0, fcBridgeYearsN.value));',
        'const fcBridgeActiveYears = computed(()=> fcBridgeYearsN.value ? fcBuyoutYears.slice(0, fcBridgeYearsN.value) : []);',
        'active-years-guard',
    ),
    # 6) 生成前拦截空买断年数
    (
        '    function fcBridgeGenerate(){\n'
        '      const sel = fcBridgeSelRows.value;',
        '    function fcBridgeGenerate(){\n'
        '      if(!fcBridgeYearsN.value){ antd.message.warning(\'请先选择买断年数\'); return; }\n'
        '      const sel = fcBridgeSelRows.value;',
        'generate-guard',
    ),
    # 7) setup 暴露 fcBuyoutYears 给模板（a-select :options 依赖）
    (
        '      fcBridgeYear, fcBridgeYearsN, fcBridgeYearRange, fcBridgeDone, fcBridgeData, fcBridgeDetailCols, fcBridgeDetailRows, fcBridgeScrollX,',
        '      fcBuyoutYears, fcBridgeYear, fcBridgeYearsN, fcBridgeYearRange, fcBridgeDone, fcBridgeData, fcBridgeDetailCols, fcBridgeDetailRows, fcBridgeScrollX,',
        'expose-buyout-years',
    ),
]

for path in FILES:
    s = io.open(path, encoding='utf-8', newline='').read()
    for old, new, label in REPS:
        c = s.count(old)
        if c != 1:
            raise SystemExit(f'[{path.split("/")[-1]}] {label}: 期望 1 处，实际 {c} 处')
        s = s.replace(old, new, 1)
    io.open(path, 'w', encoding='utf-8', newline='').write(s)
    b = open(path, 'rb').read()
    print(path.split('/')[-1], 'OK', 'CRLF=', b.count(b'\r\n'), 'reps=', len(REPS))
