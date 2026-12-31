# -*- coding: utf-8 -*-
"""3.3.2.4 标签说明：按用户整理的 5 列表格（序号/库存标签/标签说明/判断逻辑/说明）重写为 14 行完整枚举；
表外只留 1 句定义；删除旧段落与旧表。"""
import io, re, json, subprocess
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:400]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


def esc(t):
    return escape(t, quote=False)


def P(t):
    return '<p>%s</p>' % esc(t)


def op(command, content, bid):
    a = ['docs', '+update', '--doc', DOC, '--command', command,
         '--doc-format', 'xml', '--content', content, '--block-id', bid, '--as', 'user']
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', command, bid[:14], '->', ok, '' if ok else str(d)[:320])
    assert ok, d
    return d


# (序号, 库存标签, 标签说明（字段取值）, 判断逻辑（达到该取值的条件）, 说明)
ROWS = [
    ['1', '呆滞', '过去36个月无需求',
     '库存标签 ＝ 呆滞（是否呆滞 ＝ 是）且 未被替代',
     '36 个月无销量被判呆滞，且未被替代'],
    ['2', '呆滞', '被替代,过去36个月无需求',
     '库存标签 ＝ 呆滞 且 被替代（最新替代件号 非空 且 ≠ 配件号）',
     '36 个月无销量被判呆滞，且已被替代'],
    ['3', '过剩', '库存深度超过12个月',
     '库存标签 ＝ 过剩（是否过剩 ＝ 是）且 预期库存月数 ＞ 12 且 未被替代',
     '有需求但库存超过 12 个月用量，被判过剩，且未被替代'],
    ['4', '过剩', '被替代,库存深度超过12个月',
     '库存标签 ＝ 过剩 且 预期库存月数 ＞ 12 且 被替代',
     '有需求但库存超过 12 个月用量，被判过剩，且已被替代'],
    ['5', '过剩', '正常',
     '库存标签 ＝ 过剩 且 预期库存月数 ≤ 12 且 未被替代',
     '可用月数 ＞ 12 判过剩，但 预期库存月数 ≤ 12（如缺货、在途未到），需求状态为正常'],
    ['6', '过剩', '被替代,正常',
     '库存标签 ＝ 过剩 且 预期库存月数 ≤ 12 且 被替代',
     '可用月数 ＞ 12 判过剩，但 预期库存月数 ≤ 12（如缺货、在途未到），且已被替代'],
    ['7', '正常', '过去36个月无需求',
     '库存标签 ＝ 正常 且 过去36个月需求 ＝ 0 且 36个月内新件 ＝ 是 且 未被替代',
     '36 个月内新件尚无销量，不判呆滞'],
    ['8', '正常', '被替代,过去36个月无需求',
     '库存标签 ＝ 正常 且 过去36个月需求 ＝ 0 且 36个月内新件 ＝ 是 且 被替代',
     '36 个月内新件尚无销量，不判呆滞，且已被替代'],
    ['9', '正常', '过去12个月无需求',
     '库存标签 ＝ 正常 且 过去12个月需求 ＝ 0 且 过去36个月需求 ＞ 0 且 未被替代',
     '近 12 个月无销量但 36 个月内有销量，不判呆滞'],
    ['10', '正常', '被替代,过去12个月无需求',
     '库存标签 ＝ 正常 且 过去12个月需求 ＝ 0 且 过去36个月需求 ＞ 0 且 被替代',
     '近 12 个月无销量但 36 个月内有销量，不判呆滞，且已被替代'],
    ['11', '正常', '库存深度超过12个月',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ＞ 12 且 未被替代',
     '库存偏深但未判过剩（可用月数 ≤ 12，或 是否一次买断 ＝ 是，或 是否有活动 ＝ 是）'],
    ['12', '正常', '被替代,库存深度超过12个月',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ＞ 12 且 被替代',
     '库存偏深但未判过剩，且已被替代'],
    ['13', '正常', '正常',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ≤ 12 且 未被替代',
     '需求与库存匹配，未判呆滞、过剩'],
    ['14', '正常', '被替代,正常',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ≤ 12 且 被替代',
     '需求与库存匹配，且已被替代'],
]
GROUP_SPAN = {'呆滞': 2, '过剩': 4, '正常': 8}


def build_table():
    cols = ('<colgroup><col width="50"/><col width="70"/><col width="190"/>'
            '<col width="360"/><col width="250"/></colgroup>')
    th = ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x) for x in
                 ['序号', '库存标签', '标签说明（字段取值）', '判断逻辑（达到该取值的条件）', '说明'])
    first = {}
    for r in ROWS:
        first.setdefault(r[1], r[0])
    trs = []
    for seq, g, val, cond, note in ROWS:
        if first[g] == seq:
            trs.append('<tr>'
                       '<td vertical-align="top"><p>%s</p></td>' % esc(seq) +
                       '<td rowspan="%d" vertical-align="middle"><p>%s</p></td>' % (GROUP_SPAN[g], esc(g)) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(val) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(cond) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(note) +
                       '</tr>')
        else:
            trs.append('<tr>'
                       '<td vertical-align="top"><p>%s</p></td>' % esc(seq) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(val) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(cond) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(note) +
                       '</tr>')
    return ('<table>%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
            % (cols, th, ''.join(trs)))


doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))
m = re.search(r'<h4 id="([^"]+)"[^>]*seq-marker="3\.3\.2\.4"', c)
assert m, 'h4 3.3.2.4 not found'
H = m.group(1)
i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.2.5"')
seg = c[i:j]
print('h4', H, 'seg len', len(seg), 'tables in seg', seg.count('<table'))

# 旧块 id（顶层段落与旧表）
OLD_IDS = [
    'doxcnNjuzW8YK7IawhCH9yxyRtg',   # 输出字段
    'doxcnbutfrB4g99he9QzFKn2uqc',   # 判断逻辑（三步）
    'doxcnm1vacSv3HsOrd7nURJcsUb',   # ① 替代状态
    'doxcnun6tyrzIGSUbtK75nkGi60',   # ② 需求状态
    'doxcnpQyGyOrokh5RhjDFZ33eOe',   # ③ 组合
    'doxcnChKRYOcUae9KRC7LKRsLxc',   # 按库存标签分组
    'doxcn0sPpLYnPJOyB73chVk2Zwf',   # 旧表
    'doxcnmCxYnb6r9vxBqZZ9l9jbOf',   # 说明
    'doxcn5TUA7ovup1wrs27IOQVESh',   # 边界说明
    'PgNldYL9KoaveWxLIBNcvcaznkb',   # 空段
]
for bid in OLD_IDS:
    assert ('id="%s"' % bid) in seg, 'old block missing: %s' % bid
print('all old blocks located in 3.3.2.4')

# 1) 在 h4 后插入：1 句引导 + 14 行新表
intro = ('<p>标签说明 ＝ 替代前缀（最新替代件号 非空 且 ≠ 配件号 时输出「被替代,」，否则为空）'
         '＋ 需求状态；按库存标签分组的全部取值与判断逻辑如下（14 种，覆盖全部情形）：</p>')
op('block_insert_after', intro + build_table(), H)

# 2) 删除旧段落与旧表（表格 delete 不带内容；段落同样用 block_delete）
doc = fetch()
c = doc['content']
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.2.5"')]
for bid in OLD_IDS:
    if ('id="%s"' % bid) in c:
        op('block_delete', '', bid)

# 3) 校验
doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.2.5"')
seg = c[i:j]
print('AFTER REV', doc.get('revision_id'))
print('tables in 3.3.2.4:', seg.count('<table'))
print('p count (top-level rough):', seg.count('<p id='))
print('tr count:', seg.count('<tr'))
print('has all values:')
for v in ['过去36个月无需求', '被替代,过去36个月无需求', '库存深度超过12个月',
          '被替代,库存深度超过12个月', '正常', '被替代,正常', '过去12个月无需求',
          '被替代,过去12个月无需求', '被替代,正常']:
    print('  ', v, seg.count(v))
assert seg.count('<table') == 1 and seg.count('<tr') == 15, (seg.count('<table'), seg.count('<tr'))
# 旧文本不应残留
for kw in ['判断逻辑（三步）', '按库存标签分组，标签说明的所有可能取值', '边界说明', '输出字段']:
    assert kw not in seg, kw
io.open('_m_now3.xml', 'w', encoding='utf-8').write(c)
print('DONE')
