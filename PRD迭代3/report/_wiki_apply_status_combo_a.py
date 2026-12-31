# -*- coding: utf-8 -*-
"""阶段A：3.3.2.4 改为「替代状态 + 需求状态(四选一含正常)」组合标签
   - 红框3条(过去36无需求/过去12无需求/库存深度超36月)全部归入需求状态
   - 忽略活动状态；删「过去36个月有需求」，改为「正常」兜底
   - 表格插新+删旧；段落 block_replace；评论(refmap)保护；不碰空行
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
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:400]
    doc = d['data']['document']
    io.open('_wiki_refmap.json', 'w', encoding='utf-8').write(
        json.dumps(doc.get('reference_map', {}), ensure_ascii=False, indent=2))
    return doc


def op(cmd, content='', bid=None):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd,
         '--doc-format', 'xml', '--content', content, '--as', 'user']
    if bid:
        a += ['--block-id', bid]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (bid or '')[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok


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


def seg324(c):
    return c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]


def nonempty_ps(c):
    out = []
    for m in re.finditer(r'<p id="([^"]+)"[^>]*>(.*?)</p>', seg324(c), re.S):
        txt = html.unescape(re.sub('<[^>]+>', '', m.group(2))).strip()
        if txt:
            out.append((m.group(1), txt))
    return out


doc = fetch()
c = doc['content']
print('START REV', doc.get('revision_id'))
ps = nonempty_ps(c)
# 定位关键段落
p_intro1 = next(b for b, t in ps if t.startswith('输出字段：标签说明'))
p_intro2 = next(b for b, t in ps if t.startswith('判定维度'))
p_rule = next(b for b, t in ps if t.startswith('组合规则：'))
tabs = re.findall(r'<table id="([^"]+)"', seg324(c))
t_dim, t_combo = tabs[0], tabs[1]
print('  p1', p_intro1, 'p2', p_intro2, 'rule', p_rule)
print('  tables', t_dim, t_combo)

# ---- 三段引言 ----
op('block_replace', '<p>输出字段：标签说明（由「替代状态」与「需求状态」组合而成；替代状态命中才输出，需求状态四选一、必输出其一，用英文逗号拼接为一个字符串）。</p>', bid=p_intro1)
op('block_replace', '<p>判定维度（本次仅保留替代状态 ＋ 需求状态，活动状态暂不参与）：</p>', bid=p_intro2)
op('block_replace', '<p>组合规则：按「替代状态 → 需求状态」顺序拼接，用英文逗号分隔；未命中替代状态时仅输出需求状态标签。组合示例：</p>', bid=p_rule)

# ---- 维度表（5行：替代1 + 需求4含正常）----
dim_rows = [
    ('1', '替代状态', '被替代', '本报表.最新替代件号 非空 且 ≠ 本报表.配件号', '命中输出「被替代」；未命中不输出'),
    ('2', '需求状态', '过去36个月无需求', '本报表.过去36个月需求 ＝ 0', '四选一；呆滞'),
    ('3', '需求状态', '过去12个月无需求', '本报表.过去12个月需求 ＝ 0 且 本报表.过去36个月需求 ＞ 0', '四选一；部分呆滞'),
    ('4', '需求状态', '库存深度超过36个月', '本报表.过去12个月需求 ＞ 0 且 本报表.预期库存月数 ＞ 36', '四选一；库存深度过高'),
    ('5', '需求状态', '正常', '其余（过去12个月需求 ＞ 0 且 本报表.预期库存月数 ≤ 36）', '四选一；兜底，打「正常」'),
]
dimtbl = table(['序号', '维度', '标签值', '判断逻辑', '说明'], dim_rows, [50, 90, 160, 400, 190])
op('block_insert_after', dimtbl, bid=t_dim)
doc = fetch()
tabs2 = re.findall(r'<table id="([^"]+)"', seg324(doc['content']))
print('  after dim insert', tabs2)
assert len(tabs2) == 3 and t_dim in tabs2
op('block_delete', '', bid=t_dim)

# ---- 组合示例表（8种）----
combo_rows = [
    ('被替代,过去36个月无需求', '被替代 ＋ 过去36个月无需求', '已被替代且呆滞'),
    ('被替代,过去12个月无需求', '被替代 ＋ 过去12个月无需求', '已被替代且部分呆滞'),
    ('被替代,库存深度超过36个月', '被替代 ＋ 库存深度超过36个月', '已被替代且库存深度过高'),
    ('被替代,正常', '被替代 ＋ 正常', '已被替代但需求正常'),
    ('过去36个月无需求', '仅需求状态', '非被替代、呆滞'),
    ('过去12个月无需求', '仅需求状态', '非被替代、部分呆滞'),
    ('库存深度超过36个月', '仅需求状态', '非被替代、库存深度过高'),
    ('正常', '仅需求状态', '非被替代，且无上述三种异常'),
]
combotbl = table(['组合标签说明（标签说明字段取值）', '命中维度', '说明'], combo_rows, [280, 280, 240])
doc = fetch()
tabs3 = re.findall(r'<table id="([^"]+)"', seg324(doc['content']))
newdim = [t for t in tabs3 if t != t_combo and t != t_dim][0]
op('block_insert_after', combotbl, bid=t_combo)
doc = fetch()
tabs4 = re.findall(r'<table id="([^"]+)"', seg324(doc['content']))
print('  after combo insert', tabs4)
assert len(tabs4) == 3 and t_combo in tabs4
op('block_delete', '', bid=t_combo)

# ---- 终检阶段A ----
doc = fetch()
c = doc['content']
s = seg324(c)
rm = doc.get('reference_map', {}).get('comments', {})
print('REV', doc.get('revision_id'), 'COMMENTS', list(rm.keys()))
io.open('_wiki_status_combo_a_after.xml', 'w', encoding='utf-8').write(c)
for k, v in rm.items():
    m = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = m.group(1) if m else '?'
    print('  ', k, 'anchor', bid[:14], 'present', bid in c)
    assert bid in c
t = html.unescape(re.sub('<[^>]+>', ' ', s))
for kw in ['替代状态', '需求状态', '过去36个月无需求', '过去12个月无需求',
           '库存深度超过36个月', '正常', '被替代,过去36个月无需求', '被替代,正常']:
    print('  has', kw, kw in t); assert kw in t
for kw in ['曾经有活动', '活动状态', '过去36个月有需求']:
    print('  removed', kw, kw not in t); assert kw not in t
tabs = re.findall(r'<table id="([^"]+)"', s)
print('  tables', len(tabs)); assert len(tabs) == 2
print('STAGE A DONE')
