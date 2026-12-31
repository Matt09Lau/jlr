# -*- coding: utf-8 -*-
"""同步前端设计稿：库存短缺与过量预警 56 字段（列顺序/列名/数据/筛选/导出文案）。"""
import io, json, re

HP = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'


def esc_json(o):
    return json.dumps(o, ensure_ascii=False)


# ------------------ 1) 计算一致的样本数据 ------------------
def build_row(**kw):
    r = dict(kw)
    r['expStock'] = r['openPo'] + r['avail'] + r['inTransit'] - r['bo']
    w = round(0.5 * r['avg3'] + 0.3 * r['avg6'] + 0.2 * r['avg12'], 2)
    r['weightedAvg'] = w
    if w == 0:
        r['expMonths'], r['expDays'] = 999, 29970
        r['availMonths'], r['availDays'] = 999, 29970
    else:
        r['expMonths'] = round(r['expStock'] / w, 2)
        r['expDays'] = round(r['expStock'] / w * 30, 2)
        r['availMonths'] = round(r['avail'] / w, 2)
        r['availDays'] = round(r['avail'] / w * 30, 2)
    r['isDull'] = '是' if (r['d36'] == 0 and r['isNew36'] == '否') else '否'
    r['dullQty'] = r['avail'] if r['isDull'] == '是' else 0
    r['isExcess'] = '是' if (r['d12'] > 0 and r['availMonths'] > 12 and r['isAtb'] == '否'
                            and r['activity_flag'] == '否') else '否'
    r['excessQty'] = max(r['avail'] - r['d12'], 0) if r['isExcess'] == '是' else 0
    r['tag'] = '呆滞' if r['isDull'] == '是' else ('过剩' if r['isExcess'] == '是' else '正常')
    prefix = '被替代,' if (r['latest'] and r['latest'] != r['code']) else ''
    if r['d36'] == 0:
        note = '过去36个月无需求'
    elif r['d12'] == 0:
        note = '过去12个月无需求'
    elif r['expMonths'] > 12:
        note = '库存深度超过12个月'
    else:
        note = '正常'
    r['tagNote'] = prefix + note

    def warn(x):
        if x < r['orderPoint']:
            return '低库存预警'
        if x > r['target']:
            return '高库存预警'
        return '预期库存正常'
    r['warn'] = warn(r['expStock'])
    r['availWarn'] = warn(r['avail'])
    return r


BASE = [
    dict(rk='s1', org='CJLR', wh='CJV1', code='LR062541', name='前制动摩擦片', latest='LR062541',
         veh='L550', cat1='制动系统', cat2='摩擦片', abc='A', openPo=10, avail=50, inTransit=50, bo=10,
         avg3=10, avg6=9, avg12=8, latestWeighted=9.3, fastDate='2026/12/18', fastQty=60,
         d12=96, d36=300, target=100, orderPoint=75, maxLine=200, minLine=150, adjReason='',
         activity_flag='否', isNew36='否', isAtb='否',
         w1=12, w2=14, w3=10, w4=16, w5=13, w6=15, w7=11, w8=12, w9=12, w10=14, w11=11, w12=16),
    dict(rk='s2', org='CJLR', wh='CJDC', code='LR071494', name='前减振器总成', latest='LR071494',
         veh='L550', cat1='底盘', cat2='减振器', abc='A', openPo=120, avail=380, inTransit=90, bo=20,
         avg3=70, avg6=70, avg12=70, latestWeighted=70.0, fastDate='2026/12/20', fastQty=100,
         d12=840, d36=2500, target=600, orderPoint=450, maxLine=700, minLine=500, adjReason='',
         activity_flag='是', isNew36='否', isAtb='否',
         w1=68, w2=72, w3=66, w4=74, w5=70, w6=76, w7=68, w8=70, w9=72, w10=68, w11=74, w12=70),
    dict(rk='s3', org='JLR', wh='CN00', code='LR019883', name='火花塞（单支）', latest='LR019883',
         veh='X760', cat1='发动机', cat2='点火', abc='C', openPo=0, avail=120, inTransit=0, bo=0,
         avg3=0, avg6=0, avg12=0, latestWeighted=0, fastDate='2108/10/18', fastQty=0,
         d12=0, d36=45, target=60, orderPoint=40, maxLine=150, minLine=50, adjReason='',
         activity_flag='否', isNew36='否', isAtb='否',
         w1=0, w2=0, w3=0, w4=0, w5=0, w6=0, w7=0, w8=0, w9=0, w10=0, w11=0, w12=0),
    dict(rk='s4', org='CJLR', wh='CJDC', code='LR011123', name='机油滤清器总成', latest='LR011124',
         veh='L462', cat1='发动机', cat2='滤清器', abc='A', openPo=40, avail=300, inTransit=30, bo=20,
         avg3=12, avg6=12, avg12=12, latestWeighted=10.0, fastDate='2026/12/12', fastQty=80,
         d12=180, d36=260, target=220, orderPoint=150, maxLine=400, minLine=120, adjReason='',
         activity_flag='否', isNew36='否', isAtb='否',
         w1=11, w2=13, w3=12, w4=14, w5=11, w6=13, w7=12, w8=14, w9=11, w10=13, w11=12, w12=14),
    dict(rk='s5', org='JLR', wh='CJV0', code='LR095742', name='燃油泵总成', latest='LR095743',
         veh='X760', cat1='燃油', cat2='泵', abc='B', openPo=20, avail=600, inTransit=10, bo=5,
         avg3=0, avg6=0, avg12=0, latestWeighted=8.5, fastDate='2026/12/25', fastQty=30,
         d12=0, d36=0, target=150, orderPoint=100, maxLine=300, minLine=80, adjReason='',
         activity_flag='否', isNew36='否', isAtb='是',
         w1=0, w2=0, w3=0, w4=0, w5=0, w6=0, w7=0, w8=0, w9=0, w10=0, w11=0, w12=0),
    dict(rk='s6', org='CJLR', wh='CJV1', code='02C2P25272', name='空调滤清器总成', latest='02C2P25272',
         veh='L550', cat1='空调', cat2='滤清器', abc='B', openPo=80, avail=210, inTransit=40, bo=15,
         avg3=50, avg6=50, avg12=50, latestWeighted=50.0, fastDate='2026/12/16', fastQty=70,
         d12=600, d36=1500, target=400, orderPoint=300, maxLine=450, minLine=320, adjReason='',
         activity_flag='否', isNew36='否', isAtb='否',
         w1=48, w2=52, w3=46, w4=54, w5=50, w6=56, w7=48, w8=50, w9=52, w10=48, w11=54, w12=50),
    dict(rk='s7', org='JLR', wh='CN02', code='LR014376', name='发电机传动带', latest='LR014377',
         veh='X761', cat1='发动机', cat2='传动', abc='C', openPo=30, avail=95, inTransit=20, bo=10,
         avg3=20, avg6=20, avg12=20, latestWeighted=18.0, fastDate='2026/12/22', fastQty=40,
         d12=240, d36=720, target=180, orderPoint=110, maxLine=220, minLine=60, adjReason='',
         activity_flag='否', isNew36='是', isAtb='否',
         w1=19, w2=21, w3=20, w4=22, w5=19, w6=21, w7=20, w8=22, w9=19, w10=21, w11=20, w12=22),
    dict(rk='s8', org='CJLR', wh='CJV3', code='LR098763', name='雨刮片总成', latest='LR098763',
         veh='L551', cat1='车身', cat2='雨刮', abc='B', openPo=0, avail=35, inTransit=0, bo=25,
         avg3=40, avg6=40, avg12=40, latestWeighted=40.0, fastDate='2026/12/10', fastQty=50,
         d12=480, d36=1200, target=140, orderPoint=90, maxLine=250, minLine=70, adjReason='',
         activity_flag='否', isNew36='否', isAtb='是',
         w1=38, w2=42, w3=40, w4=44, w5=38, w6=42, w7=40, w8=44, w9=38, w10=42, w11=40, w12=44),
]
ROWS = [build_row(**x) for x in BASE]
# 字段顺序（与 3.4 计算输出一致，仅去掉 rk；id 键 date 放最前）
KEYS = ['date', 'org', 'wh', 'code', 'name', 'latest', 'veh', 'cat1', 'cat2', 'abc',
        'openPo', 'avail', 'inTransit', 'bo', 'expStock',
        'avg3', 'avg6', 'avg12', 'weightedAvg', 'latestWeighted',
        'expMonths', 'expDays', 'availMonths', 'availDays',
        'fastDate', 'fastQty', 'd12', 'd36',
        'target', 'orderPoint', 'maxLine', 'minLine', 'adjReason',
        'activity_flag', 'isNew36', 'isAtb',
        'isDull', 'dullQty', 'isExcess', 'excessQty', 'tag', 'tagNote', 'warn', 'availWarn'] + ['w%d' % i for i in range(1, 13)]
assert len(KEYS) == 56, len(KEYS)
out_rows = []
for r in ROWS:
    d = {'rk': r['rk']}
    for k in KEYS:
        if k == 'date':
            d[k] = '2026/12/04'
        else:
            d[k] = r[k]
    out_rows.append(d)
    print(r['rk'], r['code'], r['tag'], '|', r['tagNote'], '| warn', r['warn'], r['availWarn'],
          '| expM', r['expMonths'], '| excess', r['excessQty'], '| dull', r['dullQty'])

# ------------------ 2) 列定义 ------------------
COLS = [
    ('数据日期', 'date', 105, ['fixed:left']),
    ('销售组织', 'org', 88, ['fixed:left']),
    ('仓库', 'wh', 84, ['fixed:left']),
    ('配件号', 'code', 122, ['fixed:left', 'key:code']),
    ('配件名称', 'name', 160, []),
    ('最新替代件号', 'latest', 122, []),
    ('车型', 'veh', 78, []),
    ('一级分类', 'cat1', 96, []),
    ('二级分类', 'cat2', 94, []),
    ('分仓ABC分类', 'abc', 112, []),
    ('open_po数量', 'openPo', 112, ['right']),
    ('可用库存数量', 'avail', 118, ['right']),
    ('库间在途数量', 'inTransit', 118, ['right']),
    ('缺货数量', 'bo', 96, ['right']),
    ('预期库存数量', 'expStock', 118, ['right']),
    ('过去3个月月均销量', 'avg3', 128, ['right']),
    ('过去6个月月均销量', 'avg6', 128, ['right']),
    ('过去12个月月均销量', 'avg12', 132, ['right']),
    ('过去1年加权月均销量', 'weightedAvg', 146, ['right']),
    ('最新配件的过去1年加权月均销量', 'latestWeighted', 200, ['right']),
    ('预期库存月数', 'expMonths', 118, ['right']),
    ('预期库存天数', 'expDays', 118, ['right']),
    ('可用月数', 'availMonths', 112, ['right']),
    ('可用天数', 'availDays', 112, ['right']),
    ('预计最快到货日期', 'fastDate', 132, []),
    ('预计最快到货数量', 'fastQty', 126, ['right']),
    ('过去12个月需求', 'd12', 130, ['right']),
    ('过去36个月需求', 'd36', 130, ['right']),
    ('最新件目标库存', 'target', 132, ['right']),
    ('最新件订购点', 'orderPoint', 112, ['right']),
    ('最新件最高风控线', 'maxLine', 132, ['right']),
    ('最新件最低风控线', 'minLine', 132, ['right']),
    ('调整原因', 'adjReason', 110, []),
    ('是否有活动', 'activity_flag', 96, ['right']),
    ('36个月内新件', 'isNew36', 112, ['right']),
    ('是否一次买断', 'isAtb', 112, ['right']),
    ('是否呆滞', 'isDull', 88, ['right']),
    ('呆滞数量', 'dullQty', 102, ['right']),
    ('是否过剩', 'isExcess', 88, ['right']),
    ('过剩数量', 'excessQty', 112, ['right', 'key:over', 'sorter']),
    ('库存标签', 'tag', 102, ['key:tag']),
    ('标签说明', 'tagNote', 176, []),
    ('预期库存预警', 'warn', 126, ['right', 'key:warn']),
    ('可用预警', 'availWarn', 126, ['right', 'key:availWarn']),
] + [('未来第%d周预测' % i, 'w%d' % i, 116, ['right']) for i in range(1, 13)]
assert len(COLS) == 56, len(COLS)
TOTAL_W = sum(c[2] for c in COLS)
print('TOTAL_W', TOTAL_W)

col_parts = []
for title, di, w, flags in COLS:
    s = '{"title": %s, "dataIndex": "%s", "width": %d' % (esc_json(title), di, w)
    for f in flags:
        if f == 'right':
            s += ', "align": "right"'
        elif f == 'fixed:left':
            s += ', "fixed": "left"'
        elif f.startswith('key:'):
            s += ', "key": "%s"' % f[4:]
        elif f == 'sorter':
            s += ', "sorter": (a,b)=>a.excessQty-b.excessQty, "defaultSortOrder": "descend"'
    s += '}'
    col_parts.append(s)
COLS_JS = '[' + ', '.join(col_parts) + ']'
ROWS_JS = '[' + ', '.join(esc_json(d) for d in out_rows) + ']'

# ------------------ 3) 改 HTML ------------------
b = open(HP, 'rb').read()
assert b[:3] == b'\xef\xbb\xbf'
c = b[3:].decode('utf-8')
n0 = len(c)

# 3.1 清理 stock-alert 表格后的重复模板碎片（第二份 availWarn/tag/a-table 片段）
_marker = "                  <template v-else-if=\"column.key==='availWarn'\">"
_p1 = c.find(_marker)
_p2 = c.find(_marker, _p1 + 1)
assert _p1 > 0 and _p2 > _p1
_end = c.find('          </template>', _p2) + len('          </template>\r\n')
print('orphan removed chars:', _end - _p2)
c = c[:_p2] + c[_end:]

# 3.2 saRows
i = c.find('    const saRows = ')
j = c.find('];', i) + 2
assert i > 0
c = c[:i] + '    const saRows = ' + ROWS_JS + ';' + c[j:]
print('saRows replaced')

# 3.3 saColumns
i = c.find('    const saColumns = ')
j = c.find('];', i) + 2
assert i > 0
c = c[:i] + '    const saColumns = ' + COLS_JS + ';' + c[j:]
print('saColumns replaced')

# 3.4 表格横向滚动宽度
c = c.replace(':scroll="{x:9400}"', ':scroll="{x:%d}"' % TOTAL_W, 1)

# 3.5 数据日期格式统一
c = c.replace("const saDataDate = '2026-12-04';", "const saDataDate = '2026/12/04';", 1)

# 3.6 选项：新增标签说明
old = "const saTagOptions = [{value:'正常',label:'正常'},{value:'呆滞',label:'呆滞'},{value:'过剩',label:'过剩'}];"
new = old + ("\r\n    const saTagNoteOptions = [{value:'正常',label:'正常'},{value:'过去36个月无需求',label:'过去36个月无需求'},"
             "{value:'过去12个月无需求',label:'过去12个月无需求'},{value:'库存深度超过12个月',label:'库存深度超过12个月'},"
             "{value:'被替代',label:'被替代（含所有 被替代,xxx）'},"
             "{value:'被替代,正常',label:'被替代,正常'},{value:'被替代,过去36个月无需求',label:'被替代,过去36个月无需求'},"
             "{value:'被替代,过去12个月无需求',label:'被替代,过去12个月无需求'},"
             "{value:'被替代,库存深度超过12个月',label:'被替代,库存深度超过12个月'}];")
assert old in c
c = c.replace(old, new, 1)

# 3.7 saFilters 增加 tagNote
old = "const saFilters = reactive({org:undefined,part:'',latest:'',veh:undefined,cat1:undefined,cat2:undefined,wh:undefined,abc:undefined,warn:undefined,availWarn:undefined,tag:undefined,isDull:undefined,isExcess:undefined,activity:undefined,excessMin:undefined,dullMin:undefined,isNew36:undefined,isAtb:undefined});"
new = "const saFilters = reactive({org:undefined,part:'',latest:'',veh:undefined,cat1:undefined,cat2:undefined,wh:undefined,abc:undefined,warn:undefined,availWarn:undefined,tag:undefined,isDull:undefined,isExcess:undefined,activity:undefined,excessMin:undefined,dullMin:undefined,tagNote:undefined,isNew36:undefined,isAtb:undefined});"
assert old in c
c = c.replace(old, new, 1)

# 3.8 saViewRows 增加标签说明过滤
old = "        if(saFilters.isExcess!==undefined && saFilters.isExcess!==null && saFilters.isExcess!=='' && r.isExcess!==saFilters.isExcess) return false;\r\n        return true;"
new = ("        if(saFilters.isExcess!==undefined && saFilters.isExcess!==null && saFilters.isExcess!=='' && r.isExcess!==saFilters.isExcess) return false;\r\n"
       "        if(saFilters.tagNote){ if(saFilters.tagNote==='被替代'){ if(!String(r.tagNote||'').startsWith('被替代,')) return false; } else if(r.tagNote!==saFilters.tagNote) return false; }\r\n"
       "        return true;")
assert old in c
c = c.replace(old, new, 1)

# 3.9 saReset 增加 tagNote
old = "saFilters.tag=undefined; saFilters.isDull=undefined; saFilters.isExcess=undefined; saFilters.activity=undefined; saFilters.excessMin=undefined; saFilters.dullMin=undefined;saFilters.isNew36=undefined;saFilters.isAtb=undefined; msg('筛选条件已重置','success'); }"
new = "saFilters.tag=undefined; saFilters.isDull=undefined; saFilters.isExcess=undefined; saFilters.activity=undefined; saFilters.excessMin=undefined; saFilters.dullMin=undefined; saFilters.tagNote=undefined; saFilters.isNew36=undefined; saFilters.isAtb=undefined; msg('筛选条件已重置','success'); }"
assert old in c
c = c.replace(old, new, 1)

# 3.10 saExport 65 -> 56
old = "' 行、65 列库存短缺与过量预警明细（设计稿示意）'"
new = "' 行、56 列库存短缺与过量预警明细（设计稿示意）'"
assert old in c
c = c.replace(old, new, 1)

# 3.11 setup return 增加 saTagNoteOptions
old = "saActivityOptions, saWarnOptions, saTagOptions, saPartCount, saLatestCount,"
new = "saActivityOptions, saWarnOptions, saTagOptions, saTagNoteOptions, saPartCount, saLatestCount,"
assert old in c
c = c.replace(old, new, 1)

# 3.12 模板筛选项：按 4.2 顺序重排 + 新增标签说明
i = c.find('<div class="filter-items" style="gap:10px 16px">')
j = c.find('</div>\r\n                <div class="filter-actions">', i)
assert i > 0 and j > i
ITEMS = [
    ('销售组织', '<a-select v-model:value="saFilters.org" placeholder="全部" style="width:100px" allow-clear :options="saOrgOptions"/>'),
    ('配件号', '<a-textarea v-model:value="saFilters.part" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{ minRows:1, maxRows:1 }" style="width:222px"/><span v-if="saPartCount" class="rpt-mini" style="margin-left:0">已录入 {{ saPartCount }}</span>'),
    ('最新替代件号', '<a-textarea v-model:value="saFilters.latest" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{ minRows:1, maxRows:1 }" style="width:222px"/><span v-if="saLatestCount" class="rpt-mini" style="margin-left:0">已录入 {{ saLatestCount }}</span>'),
    ('车型', '<a-select v-model:value="saFilters.veh" placeholder="全部" style="width:96px" allow-clear :options="saVehOptions"/>'),
    ('一级分类', '<a-select v-model:value="saFilters.cat1" placeholder="全部" style="width:116px" allow-clear :options="saCat1Options"/>'),
    ('二级分类', '<a-select v-model:value="saFilters.cat2" placeholder="全部" style="width:106px" allow-clear :options="saCat2Options"/>'),
    ('仓库', '<a-select v-model:value="saFilters.wh" placeholder="全部" style="width:96px" allow-clear :options="saWhOptions"/>'),
    ('分仓ABC分类', '<a-select v-model:value="saFilters.abc" placeholder="全部" style="width:88px" allow-clear :options="saAbcOptions"/>'),
    ('预期库存预警', '<a-select v-model:value="saFilters.warn" placeholder="全部" style="width:134px" allow-clear :options="saWarnOptions"/>'),
    ('可用预警', '<a-select v-model:value="saFilters.availWarn" placeholder="全部" style="width:134px" allow-clear :options="saWarnOptions"/>'),
    ('库存标签', '<a-select v-model:value="saFilters.tag" placeholder="全部" style="width:112px" allow-clear :options="saTagOptions"/>'),
    ('是否呆滞', '<a-select v-model:value="saFilters.isDull" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/>'),
    ('呆滞数量 ≥', '<a-input-number v-model:value="saFilters.dullMin" :min="0" :precision="0" placeholder="不限" style="width:92px"/>'),
    ('是否过剩', '<a-select v-model:value="saFilters.isExcess" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/>'),
    ('是否有活动', '<a-select v-model:value="saFilters.activity" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/>'),
    ('过剩数量 ≥', '<a-input-number v-model:value="saFilters.excessMin" :min="0" :precision="0" placeholder="不限" style="width:92px"/>'),
    ('标签说明', '<a-select v-model:value="saFilters.tagNote" placeholder="全部" style="width:220px" allow-clear :options="saTagNoteOptions"/>'),
    ('36个月内新件', '<a-select v-model:value="saFilters.isNew36" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/>'),
    ('是否一次买断', '<a-select v-model:value="saFilters.isAtb" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/>'),
]
ind = ' ' * 18
items_html = '<div class="filter-items" style="gap:10px 16px">'
for label, ctrl in ITEMS:
    items_html += '\r\n' + ind + '<div class="f-item"><span class="f-label">%s</span>%s</div>' % (label, ctrl)
items_html += '\r\n                </div>'
c = c[:i] + items_html + c[j + len('</div>'):]
print('filter items replaced:', len(ITEMS))

# 写回（BOM + CRLF）
out = b'\xef\xbb\xbf' + c.encode('utf-8')
open(HP, 'wb').write(out)
print('WROTE', len(out) - n0, 'delta; total', len(out))
