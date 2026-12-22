# -*- coding: utf-8 -*-
"""阶段1：3.2 首段改为「独立输出字段+查询条件」口径；3.3.2.4 标签说明改为组合标签
   - 带评论段落用 reference-map 保护
   - 表格「插新+删旧」（block_replace 对 td 内 p 报 1011）
"""
import json, subprocess, io, re, html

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
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:400]
    doc = d['data']['document']
    io.open('_wiki_refmap.json', 'w', encoding='utf-8').write(
        json.dumps(doc.get('reference_map', {}), ensure_ascii=False, indent=2))
    return doc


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


def cell(t):
    return '<td vertical-align="top"><p>%s</p></td>' % esc(t)


def table(heads, rows, widths):
    return ('<table><colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'
            '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h) for h in heads)
            + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows)
            + '</tbody></table>')


# ============ 3.2 首段 ============
doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.2"')
j = c.find('seq-marker="3.3"')
seg = c[i:j]
p32 = re.search(r'<p id="([^"]+)"', seg).group(1)
href = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=6JkGeU'
new32 = (
    '<p><span comment-refs="c2">报表零件范围以 </span>'
    '<a href="%s"><span comment-refs="c2" text-color="rgb(100,37,208)">预期库存表</span></a>'
    '<span comment-refs="c2">.material_code（配件号） 为全集，全部进入报表、不再过滤；'
    '一次性买断件、36 个月内新件改为独立输出字段（是 / 否）并加入查询条件，不再写入标签说明，'
    '判定见 3.4 与 4.2。</span></p>'
) % href
print('3.2 first p', p32)
op('block_replace', new32, bid=p32, refmap=True)

# ============ 3.3.2.4 两段引言 ============
doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.3.2.4"')
j = c.find('seq-marker="3.3.3"')
seg = c[i:j]
ps = re.findall(r'<p id="([^"]+)"', seg)
oldtbl = re.search(r'<table id="([^"]+)"', seg).group(1)
p1, p2 = ps[0], ps[1]
print('3.3.2.4 p1/p2/table', p1, p2, oldtbl)

op('block_replace', '<p>输出字段：标签说明（由多个标签维度组合而成；各维度独立判断，命中的标签按固定顺序用英文逗号拼接为一个字符串）。</p>', bid=p1)
op('block_replace', '<p>判定维度（需求状态三选一、必输出其一；替代 / 活动 / 库存深度维度命中即输出）：</p>', bid=p2)

dim_rows = [
    ('1', '替代状态', '被替代', '本报表.最新替代件号 非空 且 ≠ 本报表.配件号', '命中输出「被替代」'),
    ('2', '需求状态', '过去36个月无需求', '本报表.过去36个月需求 ＝ 0', '三选一；呆滞'),
    ('3', '需求状态', '过去12个月无需求', '本报表.过去12个月需求 ＝ 0 且 本报表.过去36个月需求 ＞ 0', '三选一；部分呆滞'),
    ('4', '需求状态', '过去36个月有需求', '本报表.过去36个月需求 ＞ 0 且 本报表.过去12个月需求 ＞ 0', '三选一；需求正常'),
    ('5', '活动状态', '曾经有活动', '本报表.是否有活动 ＝ 是（含历史活动登记）', '命中输出「曾经有活动」'),
    ('6', '库存深度', '库存深度超过36个月', '本报表.过去12个月需求 ＞ 0 且 本报表.预期库存月数 ＞ 36', '命中输出「库存深度超过36个月」'),
]
dimtbl = table(['序号', '维度', '标签值', '判断逻辑', '说明'], dim_rows, [50, 90, 150, 400, 160])
op('block_insert_after', dimtbl, bid=oldtbl)

doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.3.2.4"')
j = c.find('seq-marker="3.3.3"')
seg = c[i:j]
tabs = re.findall(r'<table id="([^"]+)"', seg)
print('  tables after insert', tabs, 'old', oldtbl)
assert len(tabs) == 2 and oldtbl in tabs
newdim = [t for t in tabs if t != oldtbl][0]
op('block_delete', '', bid=oldtbl)

# 组合规则说明 + 组合示例表，插到新维度表之后
doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.3.2.4"')
j = c.find('seq-marker="3.3.3"')
seg = c[i:j]
assert newdim in seg, 'new dim table missing'
combo_rows = [
    ('被替代,过去36个月无需求', '被替代 ＋ 过去36个月无需求', '已被替代且呆滞'),
    ('被替代,过去36个月有需求', '被替代 ＋ 过去36个月有需求', '已被替代但需求正常'),
    ('过去36个月无需求', '仅需求状态', '非被替代、无活动、深度正常的呆滞件'),
    ('曾经有活动,过去12个月无需求', '曾经有活动 ＋ 过去12个月无需求', '历史活动件且部分呆滞'),
    ('被替代,过去36个月有需求,库存深度超过36个月', '被替代 ＋ 过去36个月有需求 ＋ 库存深度超过36个月', '多维度组合'),
]
combotbl = table(['组合标签说明（标签说明字段取值）', '命中维度', '说明'], combo_rows, [260, 300, 240])
frag = ('<p>组合规则：按「替代状态 → 需求状态 → 活动状态 → 库存深度」顺序拼接命中标签，'
        '用英文逗号分隔；未命中任何可选维度时仅输出需求状态标签。组合示例：</p>' + combotbl)
op('block_insert_after', frag, bid=newdim)

# ============ 终检阶段1 ============
doc = fetch()
c = doc['content']
rm = doc.get('reference_map', {})
io.open('_wiki_combo_1_after.xml', 'w', encoding='utf-8').write(c)
print('REV', doc.get('revision_id'))
print('COMMENTS', list(rm.get('comments', {}).keys()))
assert set(rm.get('comments', {}).keys()) == {'c1', 'c2', 'c3', 'c4', 'c5'}, 'COMMENT LOST'
for k, v in rm['comments'].items():
    m = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = m.group(1) if m else '?'
    print('  ', k, 'anchor', bid[:14], 'present', bid in c)
    assert bid in c, 'anchor missing ' + k

s32 = c[c.find('seq-marker="3.2"'):c.find('seq-marker="3.3"')]
s324 = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
for kw in ['独立输出字段', '不再写入标签说明']:
    print('  3.2 has', kw, kw in s32); assert kw in s32
for kw in ['组合', '被替代,过去36个月无需求', '被替代,过去36个月有需求', '过去36个月无需求',
           '过去36个月有需求', '曾经有活动', '库存深度超过36个月']:
    print('  3.3.2.4 has', kw, kw in s324); assert kw in s324
# 这2个已独立为输出字段，不再作为标签维度
for kw in ['36个月内新件', '一次性买断']:
    print('  3.3.2.4 removed', kw, kw not in s324); assert kw not in s324
print('  3.3.2.4 tables', len(re.findall(r'<table id=', s324)))
assert len(re.findall(r'<table id=', s324)) == 2
print('STAGE1 DONE')
