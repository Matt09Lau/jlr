# -*- coding: utf-8 -*-
"""库存预警 PRD（wiki Xj16wVHDxiRk6Kk3lRBcuH7Un1c）更新：
1) 3.2 报表取值范围：从「过滤剔除」改为「打标」，首段保留 c2 评论；删除过滤规则表。
2) 3.3.2.4 标签说明：扩展标签类型（被替代/36个月新件/一次性买断/曾经有活动/…），
   写清优先级、可组合、最终打一个标签；重建表格。
3) 4.2 查询：新增「标签说明」筛选项；重建表格。
4) 全程保留 c1~c5 评论。
"""
import json, subprocess, io, re, html
import xml.etree.ElementTree as ET

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:400]
    return d['data']['document']


def op(cmd, content='', bid=None, refmap=False):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd,
         '--doc-format', 'xml', '--content', content, '--as', 'user']
    if bid:
        a += ['--block-id', bid]
    if refmap:
        a += ['--reference-map', '@_wiki_refmap.json']
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (bid or '')[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok
    return d


def esc(s):
    return html.escape(s, quote=False)


def cell(txt):
    return '<td vertical-align="top"><p>%s</p></td>' % esc(txt)


def table_xml(heads, rows, widths):
    return ('<table><colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'
            '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h) for h in heads)
            + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows)
            + '</tbody></table>')


doc = fetch()
c = doc['content']
rm = doc.get('reference_map', {})
io.open('_wiki_322_before.xml', 'w', encoding='utf-8').write(c)
io.open('_wiki_refmap.json', 'w', encoding='utf-8').write(json.dumps(rm, ensure_ascii=False))
print('BEFORE REV', doc.get('revision_id'), 'COMMENTS', list(rm.get('comments', {}).keys()))

# 定位块
seg32 = c[c.find('seq-marker="3.2"'):c.find('seq-marker="3.3"')]
p32 = re.search(r'<p id="([^"]+)"[^>]*><span comment-refs="c2">', seg32).group(1)
t32 = re.search(r'<table id="([^"]+)"', seg32).group(1)
seg324 = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
p324a = re.search(r'<p id="([^"]+)"[^>]*><b>输出字段</b>：标签说明', seg324).group(1)
p324b = re.search(r'<p id="([^"]+)"[^>]*><b>判断逻辑</b>', seg324).group(1)
t324 = re.search(r'<table id="([^"]+)"', seg324).group(1)
seg42 = c[c.find('seq-marker="4.2"'):]
t42 = re.search(r'<table id="([^"]+)"', seg42).group(1)
print('BLOCKS', p32, t32, p324a, p324b, t324, t42)

# ===== 1) 3.2 首段改写为打标口径（保留 c2 span + reference-map）=====
href = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=6JkGeU'
content = (
    '<p><span comment-refs="c2">报表零件范围以 </span>'
    '<a href="%s"><span comment-refs="c2" text-color="rgb(100,37,208)">预期库存表</span></a>'
    '<span comment-refs="c2">.material_code（配件号） 为全集，全部进入报表、不再过滤；'
    '一次性买断件、36 个月内新件等特征改为对配件打标（不再剔除），标签写入输出字段「标签说明」，'
    '可在查询条件中筛选，判定逻辑见 3.3.2.4。</span></p>'
) % href
op('block_replace', content, bid=p32, refmap=True)

# 删除 3.2 过滤规则表
op('block_delete', '', bid=t32)

# ===== 2) 3.3.2.4 两段引言 =====
op('block_replace', '<p><b>输出字段</b>：标签说明（最终给零件打一个标签；按下列优先级自上而下命中即停）。</p>', bid=p324a)
op('block_replace', '<p><b>判断逻辑</b>（下列条件可组合；同时命中时取优先级最高的一项，最终仅输出一个标签）：</p>', bid=p324b)

# ===== 3) 3.3.2.4 标签说明表重建 =====
rows324 = [
    ('1', '被替代', '本报表.最新替代件号 非空 且 ≠ 本报表.配件号', '该件已被替代，优先标记'),
    ('2', '36个月内新件', '取 open PO.delivery_date（交货日期）最早值作为首次到货日期，距计算日期 ＜ 36 个月', '历史销量不足；原「不统计新件」规则改为打标'),
    ('3', '一次性买断', '配件主数据.is_all_time_buy（是否一次买断）＝ 是', '由 ATB 监控报表单独覆盖；原「不统计」规则改为打标'),
    ('4', '曾经有活动', '本报表.是否有活动 ＝ 是（配件主数据.是否活动件，含历史活动登记）', '活动件不判高库存预警'),
    ('5', '过去12个月无需求', '本报表.过去12个月需求 ＝ 0', '呆滞'),
    ('6', '过去36个月无需求', '本报表.过去36个月需求 ＝ 0', '呆滞'),
    ('7', '库存深度超过36个月', '本报表.过去12个月需求 ＞ 0 且 本报表.预期库存月数 ＞ 36', ''),
    ('8', '正常', '其余', '兜底'),
]
op('block_insert_after', table_xml(['序号', '标签', '判断逻辑', '说明'], rows324, [60, 150, 421, 220]), bid=t324)
d2 = fetch()
seg2 = d2['content'][d2['content'].find('seq-marker="3.3.2.4"'):d2['content'].find('seq-marker="3.3.3"')]
tables324 = re.findall(r'<table id="([^"]+)"', seg2)
print('  3.3.2.4 tables after insert:', tables324)
assert len(tables324) == 2 and t324 in tables324
op('block_delete', '', bid=t324)

# ===== 4) 4.2 查询表：解析原行 → 追加「标签说明」筛选项 → 重建 =====
d3 = fetch()
seg42n = d3['content'][d3['content'].find('seq-marker="4.2"'):]
root = ET.fromstring('<root>' + seg42n + '</root>')
tb_el = None
for el in root.iter('table'):
    tb_el = el
    break
assert tb_el is not None
rows42 = []
for tr in tb_el.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals:
        rows42.append(vals)
print('  4.2 rows parsed:', len(rows42), rows42[0], rows42[-1][0])
assert rows42[0][0] == '筛选项' or rows42[0][0] == '标签说明'  # thead has th not td; first td row is 销售组织
# 若把 thead 也读进来了，去掉表头行
if rows42 and rows42[0][0] in ('筛选项',):
    rows42 = rows42[1:]
rows42.append(['标签说明', '下拉，单选，可清空',
               '全部 / 被替代 / 36个月内新件 / 一次性买断 / 曾经有活动 / 过去12个月无需求 / 过去36个月无需求 / 库存深度超过36个月 / 正常'])
new_tbl42 = table_xml(['筛选项', '类型', '说明'], rows42, [150, 150, 410])
d4 = fetch()
seg42n2 = d4['content'][d4['content'].find('seq-marker="4.2"'):]
t42_now = re.search(r'<table id="([^"]+)"', seg42n2).group(1)
print('  4.2 table now', t42_now, 'rows', len(rows42))
op('block_insert_after', new_tbl42, bid=t42_now)
d5 = fetch()
seg42n3 = d5['content'][d5['content'].find('seq-marker="4.2"'):]
t42s = re.findall(r'<table id="([^"]+)"', seg42n3)
print('  4.2 tables after insert:', t42s)
assert len(t42s) == 2
op('block_delete', '', bid=t42_now)

# ===== 终检 =====
d6 = fetch()
c6 = d6['content']
rm6 = d6.get('reference_map', {})
io.open('_wiki_322_after.xml', 'w', encoding='utf-8').write(c6)
print('AFTER REV', d6.get('revision_id'))
print('COMMENTS', list(rm6.get('comments', {}).keys()))
assert set(rm6.get('comments', {}).keys()) == {'c1', 'c2', 'c3', 'c4', 'c5'}, 'COMMENT LOST'
for k, v in rm6['comments'].items():
    m = re.search(r'block-id="([^"]+)"', v['data'])
    bid = m.group(1) if m else '?'
    print('  ', k, 'block', bid, 'in doc?', bid in c6)
    assert bid in c6, 'comment anchor block missing: ' + k

s32 = c6[c6.find('seq-marker="3.2"'):c6.find('seq-marker="3.3"')]
s324 = c6[c6.find('seq-marker="3.3.2.4"'):c6.find('seq-marker="3.3.3"')]
s42 = c6[c6.find('seq-marker="4.2"'):]
t32txt = html.unescape(re.sub('<[^>]+>', '', s32))
t324txt = html.unescape(re.sub('<[^>]+>', '', s324))
t42txt = html.unescape(re.sub('<[^>]+>', '', s42))
print('--- 3.2 TEXT ---', t32txt[:400])
print('--- 3.3.2.4 TEXT ---', t324txt[:900])
print('--- checks ---')
for kw in ['不再过滤', '打标', '标签说明', '可在查询条件中筛选']:
    print('  3.2 has', kw, kw in t32txt)
for kw in ['被替代', '36个月内新件', '一次性买断', '曾经有活动', '过去12个月无需求', '过去36个月无需求', '库存深度超过36个月', '正常', '优先级', '最终仅输出一个标签']:
    print('  3.3.2.4 has', kw, kw in t324txt)
for kw in ['不统计all time by', '不统计36', '剔除、不进入报表']:
    print('  3.2 removed', kw, kw not in t32txt)
print('  4.2 has 标签说明', '标签说明' in t42txt)
print('  4.2 table count', len(re.findall(r'<table id=', s42)))
print('DONE')
