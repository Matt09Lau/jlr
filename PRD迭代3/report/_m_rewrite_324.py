# -*- coding: utf-8 -*-
"""3.3.2.4 标签说明：改为「判断逻辑 + 按库存标签（呆滞/过剩/正常）分组的标签说明大表」。"""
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


def table(headers, rows, widths):
    cols = ''.join('<col width="%d"/>' % w for w in widths)
    th = ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x) for x in headers)
    trs = []
    for row in rows:
        tds = ''.join('<td vertical-align="top"><p>%s</p></td>' % esc(str(x)) for x in row)
        trs.append('<tr>%s</tr>' % tds)
    return ('<table><colgroup>%s</colgroup><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
            % (cols, th, ''.join(trs)))


def op(command, content, bid, refmap=None):
    a = ['docs', '+update', '--doc', DOC, '--command', command,
         '--doc-format', 'xml', '--content', content, '--block-id', bid, '--as', 'user']
    if refmap:
        a += ['--reference-map', '@' + refmap]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', command, bid[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok, d


doc = fetch()
c = doc['content']
print('BEFORE REV', doc.get('revision_id'))
rmpath = '_m_324_refmap.json'
io.open(rmpath, 'w', encoding='utf-8').write(json.dumps(doc.get('reference_map', {}), ensure_ascii=False))

# 段1：输出字段
P1 = 'doxcnnnUHC5z4ihqp5DN5oyGd4d'
new_p1 = ('<p><b>输出字段</b>：标签说明（文本，由「替代状态」与「需求状态」组合而成：'
          '替代状态命中时作为前缀输出，需求状态四选一、必输出其一，用英文逗号拼接为一个字符串）。</p>')
op('block_replace', new_p1, P1, rmpath)

# 段2：判断逻辑引导
P2 = 'doxcn8OE19uR2kb8buLZrez4wdg'
op('block_replace', '<p><b>判断逻辑</b>（三步）：</p>', P2, rmpath)

# 在 P2 之后插入：步骤 ①②③ + 大表 + 说明
ROWS = [
    ['1', '呆滞', '过去36个月无需求',
     '库存标签 ＝ 呆滞（是否呆滞 ＝ 是）且 未被替代',
     '36 个月无销量、被判呆滞，且未被替代'],
    ['2', '呆滞', '被替代,过去36个月无需求',
     '库存标签 ＝ 呆滞 且 被替代（最新替代件号 非空 且 ≠ 配件号）',
     '36 个月无销量、被判呆滞，且已被替代'],
    ['3', '过剩', '库存深度超过12个月',
     '库存标签 ＝ 过剩 且 预期库存月数 ＞ 12 且 未被替代',
     '有需求但库存超过 12 个月用量，且未被替代'],
    ['4', '过剩', '被替代,库存深度超过12个月',
     '库存标签 ＝ 过剩 且 预期库存月数 ＞ 12 且 被替代',
     '有需求但库存超过 12 个月用量，且已被替代'],
    ['5', '过剩', '正常',
     '库存标签 ＝ 过剩 且 预期库存月数 ≤ 12 且 未被替代',
     '边界情形：可用月数 ＞ 12 但 预期库存月数 ≤ 12（可用与预期库存数量差异较大，如缺货量较高）'],
    ['6', '过剩', '被替代,正常',
     '库存标签 ＝ 过剩 且 预期库存月数 ≤ 12 且 被替代',
     '边界情形，且已被替代'],
    ['7', '正常', '正常',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ≤ 12 且 未被替代',
     '需求与库存匹配，未判呆滞、过剩'],
    ['8', '正常', '被替代,正常',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ≤ 12 且 被替代',
     '需求与库存匹配，且已被替代'],
    ['9', '正常', '库存深度超过12个月',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ＞ 12 且 未被替代',
     '库存偏深但未判过剩（可用月数 ≤ 12，或 是否一次买断 ＝ 是，或 是否有活动 ＝ 是）'],
    ['10', '正常', '被替代,库存深度超过12个月',
     '库存标签 ＝ 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ＞ 12 且 被替代',
     '库存偏深但未判过剩，且已被替代'],
    ['11', '正常', '过去12个月无需求',
     '库存标签 ＝ 正常 且 过去12个月需求 ＝ 0 且 过去36个月需求 ＞ 0 且 未被替代',
     '近 12 个月无销量但 36 个月内有销量，未判呆滞'],
    ['12', '正常', '被替代,过去12个月无需求',
     '库存标签 ＝ 正常 且 过去12个月需求 ＝ 0 且 过去36个月需求 ＞ 0 且 被替代',
     '近 12 个月无销量但 36 个月内有销量，未判呆滞，且已被替代'],
    ['13', '正常', '过去36个月无需求',
     '库存标签 ＝ 正常 且 过去36个月需求 ＝ 0 且 36个月内新件 ＝ 是 且 未被替代',
     '36 个月内新件尚无销量，不判呆滞'],
    ['14', '正常', '被替代,过去36个月无需求',
     '库存标签 ＝ 正常 且 过去36个月需求 ＝ 0 且 36个月内新件 ＝ 是 且 被替代',
     '36 个月内新件尚无销量，不判呆滞，且已被替代'],
]
TBL = table(['序号', '库存标签', '标签说明（字段取值）', '判断逻辑（达到该取值的条件）', '说明'],
            ROWS, [50, 70, 180, 340, 260])

blocks = [
    '<p>① <b>替代状态</b>：本报表.最新替代件号 非空 且 ≠ 本报表.配件号 → 命中「被替代」，否则不输出。</p>',
    '<p>② <b>需求状态</b>（四选一，按下列顺序判定、命中即止）：过去36个月无需求 ＝ 本报表.过去36个月需求 ＝ 0；'
    '过去12个月无需求 ＝ 本报表.过去12个月需求 ＝ 0 且 本报表.过去36个月需求 ＞ 0；'
    '库存深度超过12个月 ＝ 本报表.过去12个月需求 ＞ 0 且 本报表.预期库存月数 ＞ 12；其余 → 正常。</p>',
    '<p>③ <b>组合</b>：标签说明 ＝ IF(替代状态命中, "被替代," , "") ＋ 需求状态；'
    '即命中替代状态时为「被替代,需求状态」，未命中时仅为「需求状态」。</p>',
    '<p>按库存标签（呆滞 / 过剩 / 正常）分组，标签说明的所有可能取值及判断逻辑如下：</p>',
    TBL,
    '<p>说明：标签说明与库存标签相互独立计算——库存标签仅由 3.3.2.1～3.3.2.3 判定；'
    '同一「需求状态」可在不同库存标签下出现（如「过去36个月无需求」：库存标签为呆滞时为常规取值，'
    '库存标签为正常时为 36 个月内新件且尚无销量所致）。</p>',
    '<p>边界说明：是否过剩按「可用月数 ＞ 12」判定，需求状态「库存深度超过12个月」按「预期库存月数 ＞ 12」判定；'
    '当可用月数 ＞ 12 但 预期库存月数 ≤ 12（如缺货数量较大、在途未到）时，库存标签为过剩、需求状态命中「正常」，'
    '此时标签说明输出「正常」或「被替代,正常」（见上表第 5、6 行）。</p>',
]
op('block_insert_after', ''.join(blocks), P2, rmpath)

# 删除旧表1（维度表）、旧组合规则段、旧表2（组合示例）
doc = fetch()
c = doc['content']
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.2.5"')]
assert seg.count('<table') == 3, seg.count('<table')

OLD_T1 = 'doxcnssm4WRKQOc8dt09NL0jmJc'
OLD_P3 = 'doxcnWuzpRp5Bq8W63P2U0UqBqg'
OLD_T2 = 'doxcnqoqlB00cFn1Xy3MUbLqdAb'
for bid in (OLD_T1, OLD_T2, OLD_P3):
    op('block_delete', '', bid)

doc = fetch()
c = doc['content']
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.2.5"')]
print('AFTER REV', doc.get('revision_id'), 'tables in 3.3.2.4:', seg.count('<table'))
print('COMMENTS', list(doc.get('reference_map', {}).get('comments', {}).keys()))
io.open('_m_324_after.xml', 'w', encoding='utf-8').write(c)
# 校验关键内容
for kw in ['判断逻辑（三步）', '按库存标签（呆滞 / 过剩 / 正常）分组', '被替代,过去36个月无需求',
           '边界情形', '边界说明']:
    print('  has', kw, kw in seg)
print('DONE')
