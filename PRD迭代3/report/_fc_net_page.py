# -*- coding: utf-8 -*-
"""在设计稿新增「全网级库存短缺与过量预警」页面（位于分仓级下面），最小范围改动。"""
import json, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v3_content import ROWS

HTML = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
FIELDS = [r[0] for r in ROWS]
assert len(FIELDS) == 48
KEYS = ['f%d' % i for i in range(48)]
WIDTH = {
    '数据日期': 105, '仓库': 84, '采购组织': 88, '配件号': 122, '配件名称': 160,
    '最新替代件号': 122, '车型': 78, '停产时间': 100, '有效保有量': 105,
    '库存标签': 100, '标签说明': 200, '预期库存预警': 118, '可用预警': 118,
    '入库单价': 90, '呆滞库存金额': 112,
}
NUMERIC = set(FIELDS[10:28]) | set(FIELDS[29:34]) | {FIELDS[37], FIELDS[39], FIELDS[41], FIELDS[46], FIELDS[47]}
FIXED = {'数据日期', '仓库', '采购组织', '配件号'}
COLS = []
for i, name in enumerate(FIELDS):
    c = {'title': name, 'dataIndex': KEYS[i], 'width': WIDTH.get(name, 124)}
    if name in FIXED:
        c['fixed'] = 'left'
    if name in NUMERIC:
        c['align'] = 'right'
    if name in ('预期库存预警', '可用预警', '库存标签', '标签说明'):
        c['key'] = 'na' + {'预期库存预警': 'Warn', '可用预警': 'AvailWarn', '库存标签': 'Tag', '标签说明': 'TagNote'}[name]
    COLS.append(c)
SCROLL_X = sum(c['width'] for c in COLS) + 20

SAMPLES = [
    ['2026/07/04','CJDC','CJLR','LR062541','W712632S300','(W712632','密封环','LR062541','L550','—',1280,10,9,8,9.3,1200,800,120,150,40,460,50,10,540,48.12,1443.59,40.01,1200.25,'2026/07/20',40,300,200,600,100,'否','是','否',50,'否',0,'是',310,'过剩','过去36个月有需求','高库存预警','高库存预警',0.45,0],
    ['2026/07/04','CJDC','CJLR','LR071494','5H2219G437CA','(19G437','车身密封贴片','LR071494','L538','—',640,0,0,0,0,0,0,0,0,0,100,10,0,110,-1,-1,-1,-1,'',0,300,200,600,100,'否','否','否',50,'是',100,'否',0,'呆滞','过去36个月无需求','低库存预警','低库存预警',0.27,27],
    ['2026/07/04','CJDC','CJLR','LR062541','W712632S300','(W712632','密封环','LR062541','L550','—',1280,10,9,8,9.3,1200,800,120,150,5,10,0,0,15,0.65,19.38,0.43,12.92,'2026/07/20',5,300,200,600,100,'否','是','否',50,'否',0,'否',0,'正常','X540未量产','低库存预警','低库存预警',0.45,0],
    ['2026/07/04','GB09','JLR','LR018842','8H2291D437AA','(8H2291','前减振器','LR018842','L462','—',920,12,11,10,11.1,950,600,110,260,25,120,15,5,155,8.42,252.60,6.53,195.90,'2026/07/25',25,220,150,450,80,'否','否','否',50,'否',0,'否',0,'正常','正常','预期库存正常','预期库存正常',0.62,0],
    ['2026/07/04','CN00','CJLR','LR093317','9B3317C254AB','(9B3317','空调滤清器','LR093317','X760','—',1500,6,5,4,4.9,480,300,48,180,10,320,20,0,350,42.50,1275.00,38.87,1166.10,'2026/08/02',10,180,120,400,60,'否','否','否',50,'否',0,'是',140,'过剩','需求下降','高库存预警','高库存预警',0.18,0],
]
assert all(len(r) == 48 for r in SAMPLES)
ROWS_JS = []
for i, vals in enumerate(SAMPLES, 1):
    obj = {'rk': 'n%d' % i}
    obj.update({KEYS[j]: vals[j] for j in range(48)})
    ROWS_JS.append(obj)

FILTER_HTML = [
    ('采购组织', '<a-select v-model:value="naFilters.org" placeholder="全部" style="width:100px" allow-clear :options="saOrgOptions"/>'),
    ('配件号', '<a-textarea v-model:value="naFilters.part" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{ minRows:1, maxRows:1 }" style="width:222px"/><span v-if="naPartCount" class="rpt-mini" style="margin-left:0">已录入 {{ naPartCount }}</span>'),
    ('最新替代件号', '<a-textarea v-model:value="naFilters.latest" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{ minRows:1, maxRows:1 }" style="width:222px"/><span v-if="naLatestCount" class="rpt-mini" style="margin-left:0">已录入 {{ naLatestCount }}</span>'),
    ('车型', '<a-select v-model:value="naFilters.veh" placeholder="全部" style="width:96px" allow-clear :options="saVehOptions"/>'),
    ('仓库', '<a-select v-model:value="naFilters.wh" placeholder="全部" style="width:96px" allow-clear :options="naWhOptions"/>'),
    ('预期库存预警', '<a-select v-model:value="naFilters.warn" placeholder="全部" style="width:134px" allow-clear :options="saWarnOptions"/>'),
    ('可用预警', '<a-select v-model:value="naFilters.availWarn" placeholder="全部" style="width:134px" allow-clear :options="saWarnOptions"/>'),
    ('库存标签', '<a-select v-model:value="naFilters.tag" placeholder="全部" style="width:100px" allow-clear :options="naTagOptions"/>'),
    ('标签说明', '<a-select v-model:value="naFilters.tagNote" placeholder="全部" style="width:220px" allow-clear :options="naTagNoteOptions"/>'),
    ('是否呆滞', '<a-select v-model:value="naFilters.isDull" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/>'),
    ('呆滞数量 ≥', '<a-input-number v-model:value="naFilters.dullMin" :min="0" :precision="0" placeholder="不限" style="width:92px"/>'),
    ('是否过剩', '<a-select v-model:value="naFilters.isExcess" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/>'),
    ('过剩数量 ≥', '<a-input-number v-model:value="naFilters.excessMin" :min="0" :precision="0" placeholder="不限" style="width:92px"/>'),
    ('是否有活动', '<a-select v-model:value="naFilters.activity" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/>'),
    ('36个月内新件', '<a-select v-model:value="naFilters.isNew36" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/>'),
    ('是否一次买断', '<a-select v-model:value="naFilters.isAtb" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/>'),
]

TEMPLATE = '\n'.join([
    '          <!-- ============ 报表 · 全网级库存短缺与过量预警 ============ -->',
    "          <template v-else-if=\"activeMenu==='net-stock-alert'\">",
    '            <div class="toolbar-row">',
    '              <span class="svc-page-title">全网级库存短缺与过量预警</span>',
    '              <div style="margin-left:auto">',
    '                <a-button type="primary" @click="naExport">⬇ 导出</a-button>',
    '              </div>',
    '            </div>',
    '',
    '            <section class="card">',
    '              <div class="filter-row">',
    '                <div class="filter-items" style="gap:10px 16px">',
] + [
    '                  <div class="f-item"><span class="f-label">%s</span>%s</div>' % (lab, ctl)
    for lab, ctl in FILTER_HTML
] + [
    '                </div>',
    '                <div class="filter-actions">',
    '                  <a-button type="primary" @click="naQuery">查询</a-button>',
    '                  <a-button @click="naReset">重置</a-button>',
    '                  <span class="act" title="全屏" @click="toggleFull">⛶</span>',
    '                </div>',
    '              </div>',
    '            </section>',
    '',
    '            <section class="card">',
    '              <a-table size="small" bordered :columns="naColumns" :data-source="naViewRows" :pagination="{ pageSize:15, showSizeChanger:true, pageSizeOptions:[\'15\',\'30\',\'50\'] }" row-key="rk" :scroll="{x:%d}">' % SCROLL_X,
    '                <template #bodyCell="{column,record}">',
    "                  <template v-if=\"column.key==='naWarn'\">",
    "                    <span :class=\"record.f44==='高库存预警'?'sa-warn-high':(record.f44==='低库存预警'?'sa-warn-low':'sa-warn-normal')\">{{ record.f44 }}</span>",
    '                  </template>',
    "                  <template v-else-if=\"column.key==='naAvailWarn'\">",
    "                    <span :class=\"record.f45==='高库存预警'?'sa-warn-high':(record.f45==='低库存预警'?'sa-warn-low':'sa-warn-normal')\">{{ record.f45 }}</span>",
    '                  </template>',
    "                  <template v-else-if=\"column.key==='naTag'\">",
    "                    <span :class=\"record.f42==='呆滞'?'sa-tag-dull':(record.f42==='过剩'?'sa-tag-part':'sa-tag-normal')\">{{ record.f42 }}</span>",
    '                  </template>',
    '                </template>',
    '              </a-table>',
    '            </section>',
    '          </template>',
])

SETUP = '\n'.join([
    '    /* ================= 报表 · 全网级库存短缺与过量预警（48 列，仓网 CJDC / GB09 / CN00） ================= */',
    '    const naRows = ' + json.dumps(ROWS_JS, ensure_ascii=False, separators=(',', ':')) + ';',
    '    const naColumns = ' + json.dumps(COLS, ensure_ascii=False, separators=(',', ':')) + ';',
    "    const naWhOptions = ['CJDC','GB09','CN00'].map(v=>({value:v,label:v}));",
    "    const naTagOptions = [{value:'正常',label:'正常'},{value:'呆滞',label:'呆滞'},{value:'过剩',label:'过剩'}];",
    "    const naTagNoteOptions = [{value:'正常',label:'正常'},{value:'过去36个月无需求',label:'过去36个月无需求'},{value:'被替代,过去36个月无需求',label:'被替代,过去36个月无需求'},{value:'需求下降',label:'需求下降'},{value:'最小采购量限制',label:'最小采购量限制'},{value:'被替代,过去36个月有需求',label:'被替代,过去36个月有需求'},{value:'过去36个月有需求',label:'过去36个月有需求'},{value:'X540未量产',label:'X540未量产'}];",
    "    const naFilters = reactive({org:undefined,part:'',latest:'',veh:undefined,wh:undefined,warn:undefined,availWarn:undefined,tag:undefined,tagNote:undefined,isDull:undefined,dullMin:undefined,isExcess:undefined,excessMin:undefined,activity:undefined,isNew36:undefined,isAtb:undefined});",
    '    function naSplitParts(t){ return String(t||\'\').split(/[\\n,，;；\\t]+/).map(s=>s.trim()).filter(Boolean); }',
    '    const naPartCount = computed(()=>naSplitParts(naFilters.part).length);',
    '    const naLatestCount = computed(()=>naSplitParts(naFilters.latest).length);',
    '    const naViewRows = computed(()=>{',
    '      const parts=naSplitParts(naFilters.part);',
    '      const latestParts=naSplitParts(naFilters.latest);',
    '      return naRows.filter(r=>{',
    '        if(naFilters.org && r.f2!==naFilters.org) return false;',
    '        if(naFilters.veh && r.f8!==naFilters.veh) return false;',
    '        if(naFilters.wh && r.f1!==naFilters.wh) return false;',
    '        if(naFilters.warn && r.f44!==naFilters.warn) return false;',
    '        if(naFilters.availWarn && r.f45!==naFilters.availWarn) return false;',
    '        if(naFilters.tag && r.f42!==naFilters.tag) return false;',
    '        if(naFilters.tagNote && r.f43!==naFilters.tagNote) return false;',
    "        if(naFilters.isDull!==undefined && naFilters.isDull!==null && naFilters.isDull!=='' && r.f38!==naFilters.isDull) return false;",
    "        if(naFilters.isExcess!==undefined && naFilters.isExcess!==null && naFilters.isExcess!=='' && r.f40!==naFilters.isExcess) return false;",
    "        if(naFilters.activity!==undefined && naFilters.activity!==null && naFilters.activity!=='' && r.f34!==naFilters.activity) return false;",
    "        if(naFilters.isNew36!==undefined && naFilters.isNew36!==null && naFilters.isNew36!=='' && r.f35!==naFilters.isNew36) return false;",
    "        if(naFilters.isAtb!==undefined && naFilters.isAtb!==null && naFilters.isAtb!=='' && r.f36!==naFilters.isAtb) return false;",
    "        if(naFilters.dullMin!==undefined && naFilters.dullMin!==null && naFilters.dullMin!=='' && Number(r.f39)<Number(naFilters.dullMin)) return false;",
    "        if(naFilters.excessMin!==undefined && naFilters.excessMin!==null && naFilters.excessMin!=='' && Number(r.f41)<Number(naFilters.excessMin)) return false;",
    '        if(parts.length && !parts.includes(r.f3)) return false;',
    '        if(latestParts.length && !latestParts.includes(r.f7)) return false;',
    '        return true;',
    '      });',
    '    });',
    "    function naQuery(){ msg('查询完成，命中 '+naViewRows.value.length+' 行（设计稿示意）','success'); }",
    "    function naReset(){ naFilters.org=undefined; naFilters.part=''; naFilters.latest=''; naFilters.veh=undefined; naFilters.wh=undefined; naFilters.warn=undefined; naFilters.availWarn=undefined; naFilters.tag=undefined; naFilters.tagNote=undefined; naFilters.isDull=undefined; naFilters.dullMin=undefined; naFilters.isExcess=undefined; naFilters.excessMin=undefined; naFilters.activity=undefined; naFilters.isNew36=undefined; naFilters.isAtb=undefined; msg('筛选条件已重置','success'); }",
    "    function naExport(){ msg('已导出 '+naViewRows.value.length+' 行、48 列全网级库存短缺与过量预警明细（设计稿示意）','success'); }",
])

src = open(HTML, 'r', encoding='utf-8-sig', newline='').read()
lines = src.split('\n')

# 1) 删除 stock-alert 模板尾部误重复的一段（7 行）
anchor_dup = '                  <template v-else-if="column.key===\'tag\'">'
dups = [i for i, l in enumerate(lines) if l.startswith(anchor_dup)]
assert len(dups) == 2, dups
assert lines[dups[1] + 6].strip() == '</template>', lines[dups[1] + 6]
del lines[dups[1]:dups[1] + 7]

# 2) 在分仓级模板后插入全网级模板
idx = next(i for i, l in enumerate(lines) if '<!-- ============ 需求预测 / 参考零件需求预测' in l)
assert lines[idx - 1].strip() == '' and lines[idx - 2].strip() == '</template>'
lines[idx:idx] = [x + '\r' for x in TEMPLATE.split('\n')]

# 3) 菜单：在 stock-alert 下新增一项
m = [i for i, l in enumerate(lines) if "key:'stock-alert', parent:'report'" in l]
assert len(m) == 1
lines.insert(m[0] + 1, "      { type:'item', key:'net-stock-alert', parent:'report', title:'全网级库存短缺与过量预警', icon:'⚠️' },\r")

# 4) VALID_KEYS 增加 net-stock-alert
v = [i for i, l in enumerate(lines) if "'acc-weekly','stock-alert'," in l]
assert len(v) == 1
lines[v[0]] = lines[v[0]].replace("'acc-weekly','stock-alert',", "'acc-weekly','stock-alert','net-stock-alert',")

# 5) setup 数据块插在 saExport 之后
s = [i for i, l in enumerate(lines) if 'function saExport()' in l]
assert len(s) == 1
lines[s[0] + 1:s[0] + 1] = [x + '\r' for x in SETUP.split('\n')]

# 6) setup return 导出
r = [i for i, l in enumerate(lines) if 'saFilters, saViewRows, saStat, saQuery, saReset, saExport,' in l]
assert len(r) == 1
lines.insert(r[0] + 1,
             '      naRows, naColumns, naWhOptions, naTagOptions, naTagNoteOptions, naPartCount, naLatestCount,\r'
             '      naFilters, naViewRows, naQuery, naReset, naExport,\r')

out = '\n'.join(lines)
open(HTML, 'w', encoding='utf-8-sig', newline='').write(out)
print('OK lines', len(lines), 'cols', len(COLS), 'scroll', SCROLL_X)
