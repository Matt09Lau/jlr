# -*- coding: utf-8 -*-
"""V7 设计稿全网级页面：10 个年度需求列 + 操作列「查看趋势图」+ 居中弹窗折线图。仅改 net-stock-alert 范围。"""
import json, re, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v7_content import ANNUAL_LR062541

HTML = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
ROWS57 = json.load(open(r'D:/数策/捷豹路虎项目/PRD迭代3/report/_net_v7_rows.json', encoding='utf-8'))
FIELDS = [r[0] for r in ROWS57]
assert len(FIELDS) == 57

WIDTH = {
    '数据日期': 105, '仓库': 84, '采购组织': 88, '配件号': 122, '配件名称': 160,
    '最新替代件号': 122, '车型': 78, '停产时间': 100, '有效保有量': 105,
    '库存标签': 100, '标签说明': 200, '预期库存预警': 118, '可用预警': 118,
    '入库单价': 90, '呆滞库存金额': 112,
}
FIXED = {'数据日期', '仓库', '采购组织', '配件号'}
KEYMAP = {'预期库存预警': 'naWarn', '可用预警': 'naAvailWarn', '库存标签': 'naTag'}
ANNUAL = {'过去第%d年需求' % i: ANNUAL_LR062541[i - 1] for i in range(1, 11)}
NUMERIC = set(FIELDS[10:37]) | set(FIELDS[38:43]) | {FIELDS[46], FIELDS[48], FIELDS[50], FIELDS[55], FIELDS[56]}

COLS = []
for i, name in enumerate(FIELDS):
    c = {'title': name, 'dataIndex': 'f%d' % i, 'width': WIDTH.get(name, 112 if name.startswith('过去第') else 124)}
    if name in FIXED:
        c['fixed'] = 'left'
    if name in NUMERIC:
        c['align'] = 'right'
    if name in KEYMAP:
        c['key'] = KEYMAP[name]
    COLS.append(c)
COLS.append({'title': '操作', 'key': 'naOp', 'width': 100, 'fixed': 'right'})
SCROLL_X = sum(c['width'] for c in COLS) + 20

# 5 行演示数据（48列 → 57列：第16列「过去10年需求」替换为 10 个年度需求）
SAMPLES_OLD = [
    ['2026/07/04','CJDC','CJLR','LR062541','W712632S300','(W712632','密封环','LR062541','L550','—',1280,10,9,8,9.3,1200,800,120,150,40,460,50,10,540,48.12,1443.59,40.01,1200.25,'2026/07/20',40,300,200,600,100,'否','是','否',50,'否',0,'是',310,'过剩','过去36个月有需求','高库存预警','高库存预警',0.45,0],
    ['2026/07/04','CJDC','CJLR','LR071494','5H2219G437CA','(19G437','车身密封贴片','LR071494','L538','—',640,0,0,0,0,0,0,0,0,0,100,10,0,110,-1,-1,-1,-1,'',0,300,200,600,100,'否','否','否',50,'是',100,'否',0,'呆滞','过去36个月无需求','低库存预警','低库存预警',0.27,27],
    ['2026/07/04','CJDC','CJLR','LR062541','W712632S300','(W712632','密封环','LR062541','L550','—',1280,10,9,8,9.3,1200,800,120,150,5,10,0,0,15,0.65,19.38,0.43,12.92,'2026/07/20',5,300,200,600,100,'否','是','否',50,'否',0,'否',0,'正常','X540未量产','低库存预警','低库存预警',0.45,0],
    ['2026/07/04','GB09','JLR','LR018842','8H2291D437AA','(8H2291','前减振器','LR018842','L462','—',920,12,11,10,11.1,950,600,110,260,25,120,15,5,155,8.42,252.60,6.53,195.90,'2026/07/25',25,220,150,450,80,'否','否','否',50,'否',0,'否',0,'正常','正常','预期库存正常','预期库存正常',0.62,0],
    ['2026/07/04','CN00','CJLR','LR093317','9B3317C254AB','(9B3317','空调滤清器','LR093317','X760','—',1500,6,5,4,4.9,480,300,48,180,10,320,20,0,350,42.50,1275.00,38.87,1166.10,'2026/08/02',10,180,120,400,60,'否','否','否',50,'否',0,'是',140,'过剩','需求下降','高库存预警','高库存预警',0.18,0],
]
ANNUAL_BY_PART = {
    'LR062541': ANNUAL_LR062541,
    'LR071494': [0] * 10,
    'LR018842': [95, 100, 90, 105, 88, 102, 96, 94, 91, 89],
    'LR093317': [45, 50, 42, 55, 40, 52, 48, 46, 51, 51],
}
ROWS_JS = []
for i, old in enumerate(SAMPLES_OLD, 1):
    assert len(old) == 48
    vals = old[:15] + ANNUAL_BY_PART[old[3]] + old[16:]
    assert len(vals) == 57
    assert sum(ANNUAL_BY_PART[old[3]]) == old[15]
    obj = {'rk': 'n%d' % i}
    obj.update({'f%d' % j: vals[j] for j in range(57)})
    ROWS_JS.append(obj)

src = open(HTML, 'r', encoding='utf-8-sig', newline='').read()
assert '\r\n' in src


def once(old, new, tag):
    global src
    n = src.count(old)
    assert n == 1, (tag, n)
    src = src.replace(old, new, 1)
    print('OK', tag)


# 1) naRows / naColumns 单点替换
i0 = src.index('    const naRows = ')
i1 = src.index('    const naWhOptions =', i0)
once(src[i0:i1],
     '    const naRows = ' + json.dumps(ROWS_JS, ensure_ascii=False, separators=(',', ':')) + ';\r\n'
     '    const naColumns = ' + json.dumps(COLS, ensure_ascii=False, separators=(',', ':')) + ';\r\n',
     'naRows/naColumns -> 57 columns')

# 2) 模板 bodyCell 键位偏移 + 操作列 + 趋势图弹窗
old_body = (
    '                  <template v-if="column.key===\'naWarn\'">\r\n'
    '                    <span :class="record.f44===\'高库存预警\'?\'sa-warn-high\':(record.f44===\'低库存预警\'?\'sa-warn-low\':\'sa-warn-normal\')">{{ record.f44 }}</span>\r\n'
    '                  </template>\r\n'
    '                  <template v-else-if="column.key===\'naAvailWarn\'">\r\n'
    '                    <span :class="record.f45===\'高库存预警\'?\'sa-warn-high\':(record.f45===\'低库存预警\'?\'sa-warn-low\':\'sa-warn-normal\')">{{ record.f45 }}</span>\r\n'
    '                  </template>\r\n'
    '                  <template v-else-if="column.key===\'naTag\'">\r\n'
    '                    <span :class="record.f42===\'呆滞\'?\'sa-tag-dull\':(record.f42===\'过剩\'?\'sa-tag-part\':\'sa-tag-normal\')">{{ record.f42 }}</span>\r\n'
    '                  </template>\r\n'
)
new_body = (
    '                  <template v-if="column.key===\'naWarn\'">\r\n'
    '                    <span :class="record.f53===\'高库存预警\'?\'sa-warn-high\':(record.f53===\'低库存预警\'?\'sa-warn-low\':\'sa-warn-normal\')">{{ record.f53 }}</span>\r\n'
    '                  </template>\r\n'
    '                  <template v-else-if="column.key===\'naAvailWarn\'">\r\n'
    '                    <span :class="record.f54===\'高库存预警\'?\'sa-warn-high\':(record.f54===\'低库存预警\'?\'sa-warn-low\':\'sa-warn-normal\')">{{ record.f54 }}</span>\r\n'
    '                  </template>\r\n'
    '                  <template v-else-if="column.key===\'naTag\'">\r\n'
    '                    <span :class="record.f51===\'呆滞\'?\'sa-tag-dull\':(record.f51===\'过剩\'?\'sa-tag-part\':\'sa-tag-normal\')">{{ record.f51 }}</span>\r\n'
    '                  </template>\r\n'
    '                  <template v-else-if="column.key===\'naOp\'">\r\n'
    '                    <span class="link-btn" @click="naOpenTrend(record)">查看趋势图</span>\r\n'
    '                  </template>\r\n'
)
once(old_body, new_body, 'bodyCell shifted + naOp')
once('row-key="rk" :scroll="{x:5814}"', 'row-key="rk" :scroll="{x:%d}"' % SCROLL_X, 'scroll x')

modal = (
    '\r\n'
    '            <a-modal v-model:open="naTrendOpen" title="查看趋势图·全网级库存短缺与过量预警" :width="720" :footer="null" centered destroy-on-close>\r\n'
    '              <template v-if="naTrendRow">\r\n'
    '                <a-descriptions bordered size="small" :column="2" style="margin-bottom:16px;">\r\n'
    '                  <a-descriptions-item label="配件号">{{ naTrendRow.f3 }}</a-descriptions-item>\r\n'
    '                  <a-descriptions-item label="配件名称">{{ naTrendRow.f6 }}</a-descriptions-item>\r\n'
    '                  <a-descriptions-item label="仓库">{{ naTrendRow.f1 }}</a-descriptions-item>\r\n'
    '                  <a-descriptions-item label="过去10年需求合计">{{ naTrendTotal(naTrendRow) }}</a-descriptions-item>\r\n'
    '                </a-descriptions>\r\n'
    '              </template>\r\n'
    '              <div id="naTrendChart" class="rpt-chart" style="height:320px;"></div>\r\n'
    '              <div class="jlrs-modal-footer"><a-button type="primary" @click="naTrendOpen=false">关闭</a-button></div>\r\n'
    '            </a-modal>\r\n'
)
marker = '            </section>\r\n          </template>\r\n          <!-- ============ 需求预测 / 参考零件需求预测'
assert src.count(marker) == 1
once(marker, '            </section>\r\n' + modal + '          </template>\r\n          <!-- ============ 需求预测 / 参考零件需求预测', 'insert trend modal')

# 3) naViewRows 键位偏移
shift = {'f34':'f43','f35':'f44','f36':'f45','f38':'f47','f39':'f48','f40':'f49',
         'f41':'f50','f42':'f51','f43':'f52','f44':'f53','f45':'f54'}
i0 = src.index('    const naViewRows = computed(')
i1 = src.index('    /* ================= 报表 · 预测准确率', i0)
seg = src[i0:i1]
for old_k, new_k in sorted(shift.items(), key=lambda x: -int(x[0][1:])):
    seg = seg.replace('.' + old_k + '!==', '.' + new_k + '!==')
    seg = seg.replace('.' + old_k + '<', '.' + new_k + '<')
    seg = seg.replace('.' + old_k + ')', '.' + new_k + ')')
assert 'r.f44!==naFilters.warn' in seg or 'r.f53!==naFilters.warn' in seg
once(src[i0:i1], seg, 'naViewRows keys shifted')

# 4) 趋势图 setup 函数 + 导出文案
trend_js = (
    '\r\n'
    '    const naTrendOpen = ref(false);\r\n'
    '    const naTrendRow = ref(null);\r\n'
    '    let naTrendChart = null;\r\n'
    '    function naTrendYears(){ return Array.from({length:10},(_,i)=>String(2016+i)); }\r\n'
    '    function naTrendData(rec){ return naTrendYears().map((y,i)=>Number(rec[\'f\'+(15+i)]||0)); }\r\n'
    '    function naTrendTotal(rec){ return naTrendData(rec).reduce((a,b)=>a+b,0); }\r\n'
    '    function naTrendOption(rec){\r\n'
    '      return {\r\n'
    '        color:[\'#3A7CA5\'],\r\n'
    '        tooltip:{ trigger:\'axis\', valueFormatter:v=> v==null ? \'-\' : v },\r\n'
    '        grid:{ left:56, right:24, top:28, bottom:44 },\r\n'
    '        xAxis:{ type:\'category\', data:naTrendYears(), boundaryGap:false, axisLabel:{ fontSize:11, color:\'#595959\' }, axisLine:{ lineStyle:{ color:\'#d9d9d9\' } } },\r\n'
    '        yAxis:{ type:\'value\', name:\'需求\', nameTextStyle:{ fontSize:11, color:\'#595959\' }, splitLine:{ lineStyle:{ color:\'#eef1f5\' } }, axisLabel:{ fontSize:11, color:\'#595959\' } },\r\n'
    '        series:[{ type:\'line\', smooth:false, symbol:\'circle\', symbolSize:7, data:naTrendData(rec), lineStyle:{ width:2.5, color:\'#3A7CA5\' }, itemStyle:{ color:\'#E08347\' }, areaStyle:{ color:\'rgba(58,124,165,0.08)\' } }]\r\n'
    '      };\r\n'
    '    }\r\n'
    '    function naInitTrendChart(tries){\r\n'
    '      if(!naTrendOpen.value || !naTrendRow.value) return;\r\n'
    '      const el = document.getElementById(\'naTrendChart\');\r\n'
    '      if(!el || el.clientWidth<=0){ if((tries||0)<15) setTimeout(()=>naInitTrendChart((tries||0)+1),60); return; }\r\n'
    '      try{ if(naTrendChart) naTrendChart.dispose(); naTrendChart = echarts.init(el); naTrendChart.setOption(naTrendOption(naTrendRow.value)); }catch(e){}\r\n'
    '    }\r\n'
    '    function naOpenTrend(record){ naTrendRow.value = record; naTrendOpen.value = true; setTimeout(()=>naInitTrendChart(0),140); }\r\n'
    '    watch(naTrendOpen, v=>{ if(!v && naTrendChart){ try{ naTrendChart.dispose(); }catch(e){} naTrendChart = null; } });\r\n'
)
once("    function naExport(){ msg('已导出 '+naViewRows.value.length+' 行、48 列全网级库存短缺与过量预警明细（设计稿示意）','success'); }\r\n",
     "    function naExport(){ msg('已导出 '+naViewRows.value.length+' 行、57 列全网级库存短缺与过量预警明细（设计稿示意）','success'); }\r\n" + trend_js,
     'naExport + trend setup')
once('      naFilters, naViewRows, naQuery, naReset, naExport,',
     '      naFilters, naViewRows, naQuery, naReset, naExport, naTrendOpen, naTrendRow, naOpenTrend, naTrendTotal,',
     'setup return')

open(HTML, 'w', encoding='utf-8-sig', newline='').write(src)
print('DONE cols', len(COLS), 'scroll', SCROLL_X)
