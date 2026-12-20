# -*- coding: utf-8 -*-
"""库存预警页：配件名称（en）→配件名称；查询条件增加 最新替代件号 / 是否呆滞 / 是否部分呆滞；
预测数量（下个自然月）→预测数量（未来4周）= 分仓级未来第1~4周预测之和。"""
import json

p = 'JLR_主数据前端设计稿.html'
s = open(p, encoding='utf-8').read()
orig = s

# 1) 列名：配件名称（en）→ 配件名称；预测数量（下个自然月）→ 预测数量（未来4周）
old = '{"title": "配件名称（en）", "dataIndex": "name", "width": 160}'
assert s.count(old) == 1
s = s.replace(old, '{"title": "配件名称", "dataIndex": "name", "width": 160}')
old = '{"title": "预测数量（下个自然月）", "dataIndex": "fcNext", "width": 168, "align": "right"}'
assert s.count(old) == 1
s = s.replace(old, '{"title": "预测数量（未来4周）", "dataIndex": "fcNext", "width": 168, "align": "right"}')
print('[1] column titles updated')

# 2) saRows: fcNext = 未来第1~4周预测之和（分仓级）
i = s.find('const saRows = ')
j = s.find(';\n    const saColumns', i)
assert i > 0 and j > i
raw = s[i + len('const saRows = '):j]
rows = json.loads(raw)
assert len(rows) == 8
for r in rows:
    r['fcNext'] = sum(int(r['w%d' % k]) for k in range(1, 5))
print('[2] fcNext =', [r['fcNext'] for r in rows])
s = s[:i + len('const saRows = ')] + json.dumps(rows, ensure_ascii=False) + s[j:]

# 3) 查询条件 UI：新增 最新替代件号、是否呆滞、是否部分呆滞
anchor_part = '                  <div class="f-item"><span class="f-label">配件号</span><a-textarea v-model:value="saFilters.part" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{ minRows:1, maxRows:1 }" style="width:222px"/><span v-if="saPartCount" class="rpt-mini" style="margin-left:0">已录入 {{ saPartCount }}</span></div>\n'
assert s.count(anchor_part) == 1
add_latest = '                  <div class="f-item"><span class="f-label">最新替代件号</span><a-textarea v-model:value="saFilters.latest" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{ minRows:1, maxRows:1 }" style="width:222px"/><span v-if="saLatestCount" class="rpt-mini" style="margin-left:0">已录入 {{ saLatestCount }}</span></div>\n'
s = s.replace(anchor_part, anchor_part + add_latest)
anchor_tag = '                  <div class="f-item"><span class="f-label">库存标签</span><a-select v-model:value="saFilters.tag" placeholder="全部" style="width:112px" allow-clear :options="saTagOptions"/></div>\n'
assert s.count(anchor_tag) == 1
add_dull = ('                  <div class="f-item"><span class="f-label">是否呆滞</span><a-select v-model:value="saFilters.isDull" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/></div>\n'
            '                  <div class="f-item"><span class="f-label">是否部分呆滞</span><a-select v-model:value="saFilters.isPartDull" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/></div>\n')
s = s.replace(anchor_tag, anchor_tag + add_dull)
print('[3] filter UI updated')

# 4) saFilters reactive + latest count
old = "const saFilters = reactive({org:undefined,part:'',veh:undefined,cat1:undefined,cat2:undefined,wh:undefined,abc:undefined,warn:undefined,availWarn:undefined,tag:undefined,activity:undefined,overMin:undefined});"
assert s.count(old) == 1
new = "const saFilters = reactive({org:undefined,part:'',latest:'',veh:undefined,cat1:undefined,cat2:undefined,wh:undefined,abc:undefined,warn:undefined,availWarn:undefined,tag:undefined,isDull:undefined,isPartDull:undefined,activity:undefined,overMin:undefined});"
s = s.replace(old, new)
old = '    const saPartCount = computed(()=>saSplitParts(saFilters.part).length);\n'
assert s.count(old) == 1
s = s.replace(old, old + '    const saLatestCount = computed(()=>saSplitParts(saFilters.latest).length);\n')

# 5) saViewRows 过滤逻辑
old = '      const parts=saSplitParts(saFilters.part);\n'
assert s.count(old) == 1
s = s.replace(old, old + '      const latestParts=saSplitParts(saFilters.latest);\n')
old = '        if(parts.length && !parts.includes(r.code) && !parts.includes(r.latest)) return false;\n'
assert s.count(old) == 1
new = ('        if(parts.length && !parts.includes(r.code)) return false;\n'
       '        if(latestParts.length && !latestParts.includes(r.latest)) return false;\n'
       '        if(saFilters.isDull!==undefined && saFilters.isDull!==null && saFilters.isDull!==\'\' && r.isDull!==saFilters.isDull) return false;\n'
       '        if(saFilters.isPartDull!==undefined && saFilters.isPartDull!==null && saFilters.isPartDull!==\'\' && r.isPartDull!==saFilters.isPartDull) return false;\n')
s = s.replace(old, new)

# 6) saReset
old = "function saReset(){ saFilters.org=undefined; saFilters.part=''; saFilters.veh=undefined;"
assert s.count(old) == 1
s = s.replace(old, "function saReset(){ saFilters.org=undefined; saFilters.part=''; saFilters.latest=''; saFilters.veh=undefined;")
old = "saFilters.tag=undefined; saFilters.activity=undefined; saFilters.overMin=undefined;"
assert s.count(old) == 1
s = s.replace(old, "saFilters.tag=undefined; saFilters.isDull=undefined; saFilters.isPartDull=undefined; saFilters.activity=undefined; saFilters.overMin=undefined;")

# 7) setup return
old = 'saWarnOptions, saTagOptions, saPartCount,\n'
assert s.count(old) == 1
s = s.replace(old, 'saWarnOptions, saTagOptions, saPartCount, saLatestCount,\n')
print('[4-7] script model updated')

assert s != orig
open(p, 'w', encoding='utf-8').write(s)
# 终检
for kw in ['配件名称（en）', '预测数量（下个自然月）']:
    assert kw not in s, kw
for kw in ['最新替代件号', '是否呆滞', '是否部分呆滞', 'saLatestCount', '预测数量（未来4周）']:
    assert kw in s, kw
print('DONE, len', len(s))
