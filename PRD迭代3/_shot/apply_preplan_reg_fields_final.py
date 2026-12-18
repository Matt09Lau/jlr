# -*- coding: utf-8 -*-
"""成品文件 JLR_主数据前端设计稿.html 独立补丁：预计划登记日期/登记原因字段。
该文件的 filter 渲染含 poPlanBatchKeys 分支，与 vendor 版不同，故单独适配。"""
import io

OUT = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
s = io.open(OUT, encoding='utf-8', newline='').read()

def rep(old, new, tag):
    global s
    cnt = s.count(old)
    if cnt != 1:
        raise SystemExit(f'[ABORT] {tag} 命中 {cnt} 次，预期1:\n{old[:180]}')
    s = s.replace(old, new)

# 1) 生成时空登记字段
rep(
    "          supplier:(supplierData[idx % supplierData.length]||{}).supplier_name || '—',\n"
    "          bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',",
    "          supplier:(supplierData[idx % supplierData.length]||{}).supplier_name || '—',\n"
    "          bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',\n"
    "          reg_date:'', reg_reason:'',", 'sample-gen')

# 2) 样例数据登记字段
rep(
    "      supplier:(supplierData[i % supplierData.length]||{}).supplier_name || '—',\n"
    "      bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',",
    "      supplier:(supplierData[i % supplierData.length]||{}).supplier_name || '—',\n"
    "      bill_status:'—', remark:'预计划·由长周期预测审批通过后生成',\n"
    "      reg_date:'2026-11-'+String(10+i%18).padStart(2,'0'), reg_reason:'供应商同步登记',", 'sample-demo')

# 3) filter 增登记日期范围（成品特有 poPlanBatchKeys 分支）
rep(
    '                    <a-select v-if="f.type===\'select\'" v-model:value="poPlanFiltersCur[f.key]" :placeholder="f.label"\n'
    '                      :style="{width:(f.w||120)+\'px\'}" allow-clear :options="f.options.map(v=>({value:v,label:v}))"/>\n'
    '                    <a-button v-else-if="poPlanBatchKeys.includes(f.key)"',
    '                    <a-select v-if="f.type===\'select\'" v-model:value="poPlanFiltersCur[f.key]" :placeholder="f.label"\n'
    '                      :style="{width:(f.w||120)+\'px\'}" allow-clear :options="f.options.map(v=>({value:v,label:v}))"/>\n'
    '                    <a-range-picker v-else-if="f.type===\'daterange\'" v-model:value="poPlanFiltersCur[f.key]"\n'
    '                      value-format="YYYY-MM-DD" :style="{width:(f.w||240)+\'px\'}" :placeholder="[\'开始日期\',\'结束日期\']"/>\n'
    '                    <a-button v-else-if="poPlanBatchKeys.includes(f.key)"', 'filter-render')

# 4) filter 声明
rep(
    "          { key:'supplier', label:'供应商', type:'input', w:140 },\n"
    "        ],\n"
    "        columns:[\n"
    "          { title:'数据日期', key:'dd', dataIndex:'data_date', width:110,",
    "          { key:'supplier', label:'供应商', type:'input', w:140 },\n"
    "          { key:'reg_date', label:'登记日期', type:'daterange', w:240 },\n"
    "        ],\n"
    "        columns:[\n"
    "          { title:'数据日期', key:'dd', dataIndex:'data_date', width:110,", 'filter-decl')

# 5) 列表两列 + 操作列宽
rep(
    "          { title:'计算策略', key:'calc_strategy', dataIndex:'calc_strategy', width:180 },\n"
    "          { title:'操作', key:'action', width:80, fixed:'right' },",
    "          { title:'计算策略', key:'calc_strategy', dataIndex:'calc_strategy', width:180 },\n"
    "          { title:'登记日期', key:'reg_date', dataIndex:'reg_date', width:110, sorter:(a,b)=>String(a.reg_date||'').localeCompare(String(b.reg_date||'')) },\n"
    "          { title:'登记原因', key:'reg_reason', dataIndex:'reg_reason', width:150, ellipsis:true },\n"
    "          { title:'操作', key:'action', width:120, fixed:'right' },", 'columns')

# 6) 过滤逻辑
rep(
    '          const rv = r[fl.key];\n'
    '          if(rv===undefined || rv===null) return false;\n'
    '          if(poPlanBatchKeys.includes(fl.key)) return matchBatchQuery(rv, v);',
    '          const rv = r[fl.key];\n'
    "          if(fl.type==='daterange'){\n"
    '            const span = Array.isArray(v) ? v : [];\n'
    '            if(!span.length || !span[0] || !span[1]) return true;\n'
    "            return String(rv||'') >= span[0] && String(rv||'') <= span[1];\n"
    '          }\n'
    '          if(rv===undefined || rv===null) return false;\n'
    '          if(poPlanBatchKeys.includes(fl.key)) return matchBatchQuery(rv, v);', 'filter-logic')

# 7) 初始化默认值
rep(
    "poPlanCfg[k].filters.forEach(function(fl){ const d = fl.type==='select' ? undefined : ''; f[fl.key] = d; a[fl.key] = d; });",
    "poPlanCfg[k].filters.forEach(function(fl){ const d = fl.type==='select' ? undefined : (fl.type==='daterange' ? [] : ''); f[fl.key] = d; a[fl.key] = d; });", 'filter-init')

# 8) 重置默认值
rep(
    "poPlanPage.value.filters.forEach(function(fl){ const d = fl.type==='select' ? undefined : ''; f[fl.key] = d; a[fl.key] = d; });",
    "poPlanPage.value.filters.forEach(function(fl){ const d = fl.type==='select' ? undefined : (fl.type==='daterange' ? [] : ''); f[fl.key] = d; a[fl.key] = d; });", 'filter-reset')

# 9) 操作列入口
rep(
    '                    <span class="link-btn" v-if="!poPlanPage.viewOnly && poPlanCanEdit(record)" @click.stop="poPlanOpenEdit(record)">编辑</span>\n'
    '                    <span class="link-btn" @click.stop="poPlanOpenDetail(record)">详情</span>',
    '                    <span class="link-btn" v-if="!poPlanPage.viewOnly && poPlanCanEdit(record)" @click.stop="poPlanOpenEdit(record)">编辑</span>\n'
    '                    <span class="link-btn" v-if="activeMenu===\'po-preplan\'" @click.stop="preRegOpenFor(record)">登记</span>\n'
    '                    <span class="link-btn" @click.stop="poPlanOpenDetail(record)">详情</span>', 'action-link')

# 10) 登记弹窗
rep(
    '            <!-- 详情弹窗（只读） -->\n'
    '            <a-modal v-model:open="poPlanDetailOpen"',
    '            <!-- 预计划：人工登记（登记日期 / 登记原因，最多 20 字） -->\n'
    '            <a-modal v-model:open="preRegOpen" title="登记 · 预计划" :width="520" :footer="null" :mask-closable="false">\n'
    '              <template v-if="preRegRow">\n'
    '                <a-alert v-if="preRegErr" type="error" :message="preRegErr" show-icon style="margin-bottom:12px;"/>\n'
    '                <a-descriptions bordered :column="2" size="small" style="margin-bottom:16px;">\n'
    '                  <a-descriptions-item label="配件号">{{ preRegRow.part_code }}</a-descriptions-item>\n'
    '                  <a-descriptions-item label="配件名称">{{ preRegRow.part_name }}</a-descriptions-item>\n'
    '                </a-descriptions>\n'
    '                <a-form layout="vertical">\n'
    '                  <a-form-item label="登记日期" required>\n'
    '                    <a-date-picker v-model:value="preRegForm.reg_date" value-format="YYYY-MM-DD" style="width:100%" placeholder="请选择登记日期"/>\n'
    '                  </a-form-item>\n'
    '                  <a-form-item label="登记原因">\n'
    '                    <a-input v-model:value="preRegForm.reg_reason" :maxlength="20" show-count placeholder="请输入登记原因（最多 20 字）"/>\n'
    '                  </a-form-item>\n'
    '                </a-form>\n'
    '                <div class="jlrs-modal-footer">\n'
    '                  <a-button @click="preRegOpen=false">取消</a-button>\n'
    '                  <a-button type="primary" @click="preRegSave">保存</a-button>\n'
    '                </div>\n'
    '              </template>\n'
    '            </a-modal>\n'
    '\n'
    '            <!-- 详情弹窗（只读） -->\n'
    '            <a-modal v-model:open="poPlanDetailOpen"', 'reg-modal')

# 11) 状态与函数
rep(
    '    /* ---- 预计划计算详情 ---- */\n'
    '    const preDetailOpen = ref(false);',
    '    /* ---- 预计划人工登记：登记日期 / 登记原因（最多 20 字） ---- */\n'
    '    const preRegOpen = ref(false);\n'
    '    const preRegRow = ref(null);\n'
    '    const preRegForm = reactive({ reg_date:undefined, reg_reason:\'\' });\n'
    '    const preRegErr = ref(\'\');\n'
    '    function preRegOpenFor(r){\n'
    '      preRegRow.value = r;\n'
    '      preRegForm.reg_date = r.reg_date || polNow().slice(0,10);\n'
    '      preRegForm.reg_reason = r.reg_reason || \'\';\n'
    '      preRegErr.value = \'\';\n'
    '      preRegOpen.value = true;\n'
    '    }\n'
    '    function preRegSave(){\n'
    '      if(!preRegRow.value) return;\n'
    '      if(!preRegForm.reg_date){ preRegErr.value = \'请选择登记日期\'; return; }\n'
    '      if(preRegForm.reg_reason && String(preRegForm.reg_reason).length > 20){ preRegErr.value = \'登记原因最多 20 字\'; return; }\n'
    '      const target = fcPrePlanData.find(function(x){ return x.id===preRegRow.value.id; });\n'
    '      if(target){ target.reg_date = preRegForm.reg_date; target.reg_reason = preRegForm.reg_reason; }\n'
    '      preRegOpen.value = false;\n'
    '      msg(\'已登记（\' + preRegRow.value.part_code + \'）\', \'success\');\n'
    '    }\n'
    '    /* ---- 预计划计算详情 ---- */\n'
    '    const preDetailOpen = ref(false);', 'reg-state')

# 12) 导出
rep(
    '      preDetailOpen, preDetailRow, preDetailCols, preDetailRows, openPreDetail,',
    '      preDetailOpen, preDetailRow, preDetailCols, preDetailRows, openPreDetail,\n'
    '      preRegOpen, preRegRow, preRegForm, preRegErr, preRegOpenFor, preRegSave,', 'export')

io.open(OUT, 'w', encoding='utf-8', newline='\n').write(s)
b = open(OUT, 'rb').read()
print(f'[OK] CRLF={b.count(bytes([13,10]))} LF={b.count(bytes([10]))} DONE')
