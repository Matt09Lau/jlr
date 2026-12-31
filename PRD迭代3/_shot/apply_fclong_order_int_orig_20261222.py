# -*- coding: utf-8 -*-
"""2026-12-22 设计稿改动：
1) 长周期已审批页按钮顺序：导出全部模型数据 / 批量导入调整 / 批量圆整 / 生成预计划 / 全量生成预计划 / 生成计划
2) 生成计划弹窗计划类型：Bridge Buy 在前、All Time Buy 在后
3) 生成计划弹窗明细全部取整（不出现小数）
4) 预计划 / ATB 计算详情弹窗：新增「原始预测值」（调整前），原「原始预测值」改名「调整后预测值」

成品 HTML 为实际交付基线（CRLF），template.html 同步应用共有部分（LF）。
"""
import io

BUILT = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
TMPL = r'D:/数策/捷豹路虎项目/.workbuddy/vendor/template.html'


def read_norm(path):
    raw = open(path, 'rb').read()
    crlf = b'\r\n' in raw
    return raw.decode('utf-8').replace('\r\n', '\n'), crlf


def write_norm(path, s, crlf):
    out = s.replace('\n', '\r\n') if crlf else s
    open(path, 'wb').write(out.encode('utf-8'))


def rep(s, old, new, label, path):
    c = s.count(old)
    if c != 1:
        raise SystemExit(f'[{path}] {label}: 期望 1 处，实际 {c} 处')
    return s.replace(old, new, 1)


# ---------- 两文件共有替换 ----------
COMMON = [
    # 2) 计划类型顺序：Bridge Buy 在前
    (
        '<a-radio-button value="atb">All Time Buy</a-radio-button>\n'
        '                      <a-radio-button value="bb">Bridge Buy</a-radio-button>',
        '<a-radio-button value="bb">Bridge Buy</a-radio-button>\n'
        '                      <a-radio-button value="atb">All Time Buy</a-radio-button>',
        'radio-order',
    ),
    # 3) 生成计划明细取整：ATB 明细 / 合计（用 fcGenPlanAtbSelRows / __AT_TOTAL__ 定位，避免误改旧一次买断弹窗）
    (
        '      const toIdx = poAtbBuyoutToIdx(eop);\n'
        '      const row = { id:r.id, part_code:r.part_code, part_name:r.part_name, eop_year:eop, buyout_interval:poAtbBuyoutInterval(eop) };\n'
        '      let total = 0;\n'
        '      fcLongKeys.forEach(function(k, ki){\n'
        "        if(ki > toIdx){ row[k] = '—'; return; }\n"
        '        const v = Number(r[k]) || 0; row[k] = v; total += v;\n'
        '      });\n'
        '      row.total = Math.round(total * 100) / 100;',
        '      const toIdx = poAtbBuyoutToIdx(eop);\n'
        '      const row = { id:r.id, part_code:r.part_code, part_name:r.part_name, eop_year:eop, buyout_interval:poAtbBuyoutInterval(eop) };\n'
        '      let total = 0;\n'
        '      fcLongKeys.forEach(function(k, ki){\n'
        "        if(ki > toIdx){ row[k] = '—'; return; }\n"
        '        const v = Math.max(0, Math.round(Number(r[k]) || 0)); row[k] = v; total += v;\n'
        '      });\n'
        '      row.total = Math.round(total);',
        'atb-int-rows',
    ),
    (
        "      const t = { id:'__AT_TOTAL__', part_code:'合计', part_name:'共 ' + rows.length + ' 个配件', eop_year:'', buyout_interval:'' };\n"
        '      let grand = 0;\n'
        '      fcLongKeys.forEach(function(k){\n'
        '        let s = 0, cnt = 0;\n'
        '        rows.forEach(function(r){ const v = Number(r[k]); if(!isNaN(v)){ s += v; cnt++; } });\n'
        "        t[k] = cnt ? Math.round(s * 100) / 100 : '—';\n"
        '        grand += s;\n'
        '      });\n'
        '      t.total = Math.round(grand * 100) / 100;',
        "      const t = { id:'__AT_TOTAL__', part_code:'合计', part_name:'共 ' + rows.length + ' 个配件', eop_year:'', buyout_interval:'' };\n"
        '      let grand = 0;\n'
        '      fcLongKeys.forEach(function(k){\n'
        '        let s = 0, cnt = 0;\n'
        '        rows.forEach(function(r){ const v = Number(r[k]); if(!isNaN(v)){ s += v; cnt++; } });\n'
        "        t[k] = cnt ? Math.round(s) : '—';\n"
        '        grand += s;\n'
        '      });\n'
        '      t.total = Math.round(grand);',
        'atb-int-total',
    ),
    # 3) 生成计划明细取整：BB 明细 / 合计
    (
        '          const v = Number(r[k]) || 0;\n'
        '          row[k] = v;\n'
        '          total += v;\n'
        '        });\n'
        '        row.total = Math.round(total * 100) / 100;',
        '          const v = Math.max(0, Math.round(Number(r[k]) || 0));\n'
        '          row[k] = v;\n'
        '          total += v;\n'
        '        });\n'
        '        row.total = Math.round(total);',
        'bb-int-rows',
    ),
    (
        '        t[k] = Math.round(s * 100) / 100;\n'
        '        grand += s;\n'
        '      });\n'
        '      t.total = Math.round(grand * 100) / 100;',
        '        t[k] = Math.round(s);\n'
        '        grand += s;\n'
        '      });\n'
        '      t.total = Math.round(grand);',
        'bb-int-total',
    ),
    # 4) 详情弹窗两行
    (
        "      const rows = [\n"
        "        line('原始预测值', r.calcRaw),\n"
        "        line('扣减库存后', r.calcStep),\n"
        '      ];',
        "      const rows = [\n"
        "        line('原始预测值', r.calcOrig || r.calcRaw),\n"
        "        line('调整后预测值', r.calcRaw),\n"
        "        line('扣减库存后', r.calcStep),\n"
        '      ];',
        'pre-detail-orig',
    ),
    (
        '      return [\n'
        "        line('原始预测值', r.calcRaw),\n"
        "        line('扣减库存后', r.calcStep),\n"
        "        line('取整差额分摊', r.calcAlloc),",
        '      return [\n'
        "        line('原始预测值', r.calcOrig || r.calcRaw),\n"
        "        line('调整后预测值', r.calcRaw),\n"
        "        line('扣减库存后', r.calcStep),\n"
        "        line('取整差额分摊', r.calcAlloc),",
        'atb-detail-orig',
    ),
    # 4) 原始预测值（调整前）来源 helper
    (
        'const fcPrePlanData = Vue.reactive([]);',
        'const fcPrePlanData = Vue.reactive([]);\n'
        '// 详情弹窗「原始预测值」＝人工调整前的系统原始预测值（取 _orig 快照；无快照时回退 calcOrig / 当前值）\n'
        'function fcPlanOrig(src, toIdx){\n'
        '  const s = (src && (src._orig || src.calcOrig)) || src || {};\n'
        '  const o = {};\n'
        '  fcLongKeys.forEach(function(k,i){\n'
        '    o[k] = (toIdx !== undefined && i > toIdx) ? 0 : Math.max(0, Math.round(Number(s[k])||0));\n'
        '  });\n'
        '  return o;\n'
        '}',
        'fcPlanOrig-helper',
    ),
    # 4) 四处数据构造带 calcOrig
    (
        "      calcRaw:raw, calcStep:c.step,\n"
        "      supplier:(supplierData[i % supplierData.length]||{}).supplier_name",
        "      calcOrig: fcPlanOrig(src), calcRaw:raw, calcStep:c.step,\n"
        "      supplier:(supplierData[i % supplierData.length]||{}).supplier_name",
        'pre-sample-calcorig',
    ),
    (
        '      toIdx:toIdx, calcRaw:raw, calcStep:step, calcAlloc:alloc, calcFinal:final,',
        '      toIdx:toIdx, calcOrig: fcPlanOrig(src, toIdx), calcRaw:raw, calcStep:step, calcAlloc:alloc, calcFinal:final,',
        'atb-sample-calcorig',
    ),
    (
        '          calc_strategy:c.calc_strategy, calcRaw:raw, calcStep:c.step,\n'
        '        }, c.final);',
        '          calc_strategy:c.calc_strategy, calcOrig: fcPlanOrig(r, toIdx), calcRaw:raw, calcStep:c.step,\n'
        '        }, c.final);',
        'pre-eop-calcorig',
    ),
]

# ---------- 成品 HTML 专属：按钮顺序 + 拆回两个预计划按钮 ----------
BUILT_ONLY = [
    (
        '          calcRaw:raw, calcStep:c.step,\n'
        '          supplier:supplierName,',
        '          calcOrig: fcPlanOrig(r), calcRaw:raw, calcStep:c.step,\n'
        '          supplier:supplierName,',
        'built-pre-gen-calcorig',
    ),
    # 在「全量导出」后集中插入按序的 6 个业务按钮
    (
        '                <a-button v-if="!activeDef.noExport" :type="activeMenu.startsWith(\'inv-\')?\'primary\':\'link\'" :style="activeMenu.startsWith(\'inv-\')?{}:{padding:0}" @click="genExportCsv(true)">全量导出</a-button>',
        '                <a-button v-if="!activeDef.noExport" :type="activeMenu.startsWith(\'inv-\')?\'primary\':\'link\'" :style="activeMenu.startsWith(\'inv-\')?{}:{padding:0}" @click="genExportCsv(true)">全量导出</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\'" data-act="fc-long-export-all-models" @click="fcExportAllLongModels">导出全部模型数据</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\'" @click="fcBatchImportOpen=true">⬆ 批量导入调整</a-button>\n'
        '                <a-tooltip v-if="activeMenu===\'fc-long\' || (activeMenu===\'fc-long-draft\' && draftEnabled.value)" :title="fcBatchBtnTitle">\n'
        '                  <span style="display:inline-block;"><a-button :disabled="!fcLongBatchTargets.length" @click="fcLongBatchM.open=true">批量圆整{{ fcBatchHasSel ? \'（\' + fcBatchSelIds.length + \'）\' : \'\' }}</a-button></span>\n'
        '                </a-tooltip>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :disabled="!fcLongSel.length || !fcLongSelApproved" @click="fcLongPreAll=false;fcPreOpen=true;fcPreDone=false" title="须所选配件均审批通过；预计划仅供供应商数据同步，不生成实际计划">生成预计划</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" @click="fcLongPreAll=true;fcPreOpen=true;fcPreDone=false" title="无需勾选，直接对全部已审批零件生成预计划">全量生成预计划</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :disabled="!fcLongSel.length || !fcLongSelApproved" @click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'\';fcBridgeYearsN=null" title="须所选配件均审批通过后方可生成">生成计划</a-button>',
        'built-toolbar-insert',
    ),
    # 删除原位置的四个按钮
    (
        '                <a-button v-if="activeMenu===\'fc-long\'" @click="fcBatchImportOpen=true">⬆ 批量导入调整</a-button>\n',
        '',
        'built-del-import',
    ),
    (
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :disabled="!fcLongSel.length || !fcLongSelApproved" @click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'\';fcBridgeYearsN=null" title="须所选配件均审批通过后方可生成">生成计划</a-button>\n'
        '                <a-tooltip v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :title="fcPreBtnTitle">\n'
        '                  <span style="display:inline-block;"><a-button :disabled="!fcPreBatchTargets.length" @click="fcPreOpen=true;fcPreDone=false">生成预计划</a-button></span>\n'
        '                </a-tooltip>\n'
        '                <a-tooltip v-if="activeMenu===\'fc-long\' || (activeMenu===\'fc-long-draft\' && draftEnabled.value)" :title="fcBatchBtnTitle">\n'
        '                  <span style="display:inline-block;"><a-button :disabled="!fcLongBatchTargets.length" @click="fcLongBatchM.open=true">批量圆整{{ fcBatchHasSel ? \'（\' + fcBatchSelIds.length + \'）\' : \'\' }}</a-button></span>\n'
        '                </a-tooltip>\n',
        '',
        'built-del-old-cluster',
    ),
    (
        '                <a-button v-if="activeMenu===\'fc-long\'" data-act="fc-long-export-all-models" @click="fcExportAllLongModels">导出全部模型数据</a-button>\n',
        '',
        'built-del-export-models',
    ),
    # 恢复 fcLongPreAll 口径（保留迭代8 免拦截/自动圆整/双份预计划优化）
    (
        '    const fcPreBatchTargets = computed(()=>{\n'
        '      const src = fcLongSel.value.length ? fcLongSelRows.value : (pageDefs[\'fc-long\'] ? genFiltered.value : []);\n'
        '      return src.filter(r=> r.app_status===\'审批通过\');\n'
        '    });\n'
        '    const fcPreTargets = fcPreBatchTargets;\n'
        '    const fcPreBtnTitle = computed(()=> fcPreBatchTargets.value.length === 0\n'
        '      ? \'当前查询条件下无可生成预计划的零件\'\n'
        '      : (fcLongSel.value.length ? (\'仅对已勾选的 \'+fcPreBatchTargets.value.length+\' 个已审批零件生成预计划\') : \'未勾选零件：对当前查询条件下全部已审批零件生成预计划\'));',
        '    const fcLongPreAll = ref(false); // true=全量生成预计划（全部已审批）；false=仅生成勾选零件\n'
        '    const fcLongApprovedRows = computed(()=> fcLongData.filter(r=> r.app_status===\'审批通过\'));\n'
        '    const fcPreBatchTargets = computed(()=>{\n'
        '      const src = fcLongSel.value.length ? fcLongSelRows.value : (pageDefs[\'fc-long\'] ? genFiltered.value : []);\n'
        '      return src.filter(r=> r.app_status===\'审批通过\');\n'
        '    });\n'
        '    const fcPreTargets = computed(()=> fcLongPreAll.value\n'
        '      ? fcLongApprovedRows.value\n'
        '      : fcLongSelRows.value.filter(r=> r.app_status===\'审批通过\'));\n'
        '    const fcPreDesc = computed(()=> fcLongPreAll.value\n'
        '      ? (\'无需勾选，将对全部已审批的 \'+fcPreTargets.value.length+\' 个配件生成预计划\')\n'
        '      : (\'已选择 \'+fcPreTargets.value.length+\' 个配件（须均已审批通过）\'));',
        'built-pre-targets',
    ),
    (
        '      if(!sel.length){ antd.message.warning(\'当前查询条件下无可生成预计划的零件\'); return; }',
        '      if(!sel.length){ antd.message.warning(fcLongPreAll.value?\'暂无已审批通过的配件可生成预计划\':\'请先勾选已审批通过的配件生成预计划\'); return; }',
        'built-pre-warn',
    ),
    (
        '            <a-modal v-model:open="fcPreOpen" title="生成预计划 · 长周期预测报表" :width="1200" :footer="null" :mask-closable="false">',
        '            <a-modal v-model:open="fcPreOpen" :title="(fcLongPreAll?\'全量生成预计划\':\'生成预计划\') + \' · 长周期预测报表\'" :width="1200" :footer="null" :mask-closable="false">',
        'built-pre-modal-title',
    ),
    (
        "                  :locale=\"{emptyText: '当前查询条件下无可生成预计划的已审批配件'}\"/>\n"
        '                <div class="jlrs-modal-footer">\n'
        '                  <a-button @click="fcPreOpen=false">取 消</a-button>\n'
        '                  <a-button type="primary" @click="fcPreGenerate">生成预计划</a-button>',
        "                  :locale=\"{emptyText: fcLongPreAll?'暂无已审批通过的配件可生成预计划':'请先在长周期预测报表中勾选已审批通过的配件'}\"/>\n"
        '                <div class="jlrs-modal-footer">\n'
        '                  <a-button @click="fcPreOpen=false;fcLongPreAll=false">取 消</a-button>\n'
        '                  <a-button type="primary" @click="fcPreGenerate">{{ fcLongPreAll?\'全量生成预计划\':\'生成预计划\' }}</a-button>',
        'built-pre-modal-footer',
    ),
    (
        '                  <a-button type="primary" @click="fcPreOpen=false">完 成</a-button>',
        '                  <a-button type="primary" @click="fcPreOpen=false;fcLongPreAll=false">完 成</a-button>',
        'built-pre-modal-done',
    ),
    (
        '      fcPreOpen, fcPreDone, fcPreGenerate, fcPrePlanData, fcPreTargets, fcPreBatchTargets, fcPreBtnTitle,',
        '      fcPreOpen, fcPreDone, fcPreGenerate, fcPrePlanData, fcLongPreAll, fcLongApprovedRows, fcPreTargets, fcPreBatchTargets, fcPreDesc,',
        'built-pre-return',
    ),
]

# ---------- template.html 专属：按钮区重排（原本已有两个预计划按钮） ----------
TMPL_ONLY = [
    (
        '          calcRaw:raw, calcStep:c.step,\n'
        "          supplier:(supplierData[idx % supplierData.length]||{}).supplier_name",
        '          calcOrig: fcPlanOrig(r), calcRaw:raw, calcStep:c.step,\n'
        "          supplier:(supplierData[idx % supplierData.length]||{}).supplier_name",
        'tmpl-pre-gen-calcorig',
    ),
    (
        '                <a-button :type="activeMenu.startsWith(\'inv-\')?\'primary\':\'link\'" :style="activeMenu.startsWith(\'inv-\')?{}:{padding:0}" @click="genExportCsv(true)">全量导出</a-button>',
        '                <a-button :type="activeMenu.startsWith(\'inv-\')?\'primary\':\'link\'" :style="activeMenu.startsWith(\'inv-\')?{}:{padding:0}" @click="genExportCsv(true)">全量导出</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\'" data-act="fc-long-export-all-models" @click="fcExportAllLongModels">导出全部模型数据</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\'" @click="fcBatchImportOpen=true">⬆ 批量导入调整</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' || (activeMenu===\'fc-long-draft\' && draftEnabled.value)" :disabled="!fcBatchSelIds.length" @click="fcLongBatchM.open=true">批量圆整（{{ fcBatchSelIds.length }}）</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :disabled="!fcLongSelApproved" @click="fcLongPreAll=false;fcPreOpen=true;fcPreDone=false" title="须所选配件均审批通过；预计划仅供供应商数据同步，不生成实际计划">生成预计划</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" @click="fcLongPreAll=true;fcPreOpen=true;fcPreDone=false" title="无需勾选，直接对全部已审批零件生成预计划">全量生成预计划</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :disabled="!fcLongSel.length || !fcLongSelApproved" @click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'\';fcBridgeYearsN=null" title="须所选配件均审批通过后方可生成">生成计划</a-button>',
        'tmpl-toolbar-insert',
    ),
    ('                <a-button v-if="activeMenu===\'fc-long\'" @click="fcBatchImportOpen=true">⬆ 批量导入调整</a-button>\n', '', 'tmpl-del-import'),
    (
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :disabled="!fcLongSel.length || !fcLongSelApproved" @click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'\';fcBridgeYearsN=null" title="须所选配件均审批通过后方可生成">生成计划</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" :disabled="!fcLongSelApproved" @click="fcLongPreAll=false;fcPreOpen=true;fcPreDone=false" title="须所选配件均审批通过；预计划仅供供应商数据同步，不生成实际计划">生成预计划</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' && fcLongTab===\'已审批\'" @click="fcLongPreAll=true;fcPreOpen=true;fcPreDone=false" title="无需勾选，直接对全部已审批零件生成预计划">全量生成预计划</a-button>\n'
        '                <a-button v-if="activeMenu===\'fc-long\' || (activeMenu===\'fc-long-draft\' && draftEnabled.value)" :disabled="!fcBatchSelIds.length" @click="fcLongBatchM.open=true">批量圆整（{{ fcBatchSelIds.length }}）</a-button>\n',
        '',
        'tmpl-del-old-cluster',
    ),
    ('                <a-button v-if="activeMenu===\'fc-long\'" data-act="fc-long-export-all-models" @click="fcExportAllLongModels">导出全部模型数据</a-button>\n', '', 'tmpl-del-export-models'),
]


def apply(path, reps):
    s, crlf = read_norm(path)
    # 先删旧按钮、后插新按钮，避免新插入内容与删除锚点重复
    reps = sorted(reps, key=lambda x: 1 if x[2].endswith('-insert') else 0)
    for old, new, label in reps:
        s = rep(s, old, new, label, path)
    write_norm(path, s, crlf)
    raw = open(path, 'rb').read()
    print(path.split('/')[-1], 'OK', 'CRLF=', raw.count(b'\r\n'), 'LF=', raw.count(b'\n'), 'reps=', len(reps))


import sys
if '--tmpl-only' not in sys.argv:
    apply(BUILT, COMMON + BUILT_ONLY)
apply(TMPL, COMMON + TMPL_ONLY)
