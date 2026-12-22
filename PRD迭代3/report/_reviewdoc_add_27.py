# -*- coding: utf-8 -*-
"""在迭代8需求文档补充库存短缺与过量预警的评审意见（2.7 章节）。"""
import io
import re
import json
import subprocess
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'MhgYwG1rGiGt3kkEVN3c58D6n4c'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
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


def p(t):
    return '<p>%s</p>' % esc(t)


def li(t):
    return '<li>%s</li>' % esc(t)


def h(tag, marker, t):
    return '<%s seq="auto" seq-level="auto" seq-marker="%s">%s</%s>' % (
        tag, esc(marker), esc(t), tag)


def table(headers, rows, widths):
    cols = ''.join('<col width="%d"/>' % w for w in widths)
    th = ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x) for x in headers)
    trs = []
    for row in rows:
        tds = ''.join('<td vertical-align="top"><p>%s</p></td>' % esc(str(x)) for x in row)
        trs.append('<tr>%s</tr>' % tds)
    return ('<table><colgroup>%s</colgroup><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
            % (cols, th, ''.join(trs)))


doc = fetch()
c = doc['content']
rm = doc.get('reference_map', {})
print('BEFORE REV', doc.get('revision_id'), 'COMMENTS', sorted(rm.get('comments', {}).keys()))
assert 'seq-marker="2.7"' not in c, '2.7 已存在，勿重复添加'

# 最后一个块：2.6.2 表格之后的空段落
last = re.search(r'<p id="([^"]+)"[^>]*></p>\s*$', c)
assert last, '未找到文末空段落'
anchor = last.group(1)
print('ANCHOR', anchor)

blocks = []
blocks.append(h('h2', '2.7', '库存短缺与过量预警报表'))
blocks.append(p('本次评审确认以下调整，输出字段以「计算输出（59 个）」为准，相关过程字段与结果字段相邻放置。'))

blocks.append(h('h3', '2.7.1', '过去 1 年加权月均销量'))
blocks.append(p('原「过去 3 个月月均销量」调整为「过去 1 年加权月均销量」：过去 1 年加权月均销量 ＝ 0.5 × 过去 3 个月月均销量 ＋ 0.3 × 过去 6 个月月均销量 ＋ 0.2 × 过去 12 个月月均销量；过去 N 个月月均销量 ＝ 指标宽表「过去 N 月销量（N＝3/6/12）」÷ N，按配件实际销量计算，无数据记 0，结果保留 2 位小数。'))
blocks.append(p('预期库存月数/天数、可用月数/天数的分母统一改为该加权值：月数 ＝ IFERROR(库存数量 ÷ 过去 1 年加权月均销量, 999)，天数 ＝ 月数 × 30；分母为 0（或空）时月数记 999、天数记 29970。'))
blocks.append(p('过去 3/6/12 个月月均销量（过程字段）与过去 1 年加权月均销量（结果字段）均加入输出表，相邻放置。'))

blocks.append(h('h3', '2.7.2', '呆滞判断与过剩判断'))
blocks.append(p('呆滞判断：过去 36 个月需求 ＝ 0 且 36 个月内新件 ＝ 否 → 是否呆滞 ＝ 是，其余为否；新增「呆滞数量」＝ IF(是否呆滞 ＝ 是, 可用库存数量, 0)。'))
blocks.append(p('原「部分呆滞」改为「过剩判断」：过去 12 个月需求 ＞ 0 且 可用月数 ＞ 12 个月，且 是否一次买断 ＝ 否、是否有活动 ＝ 否 → 是否过剩 ＝ 是，其余为否；新增「过剩数量」＝ IF(是否过剩 ＝ 是, MAX(可用库存数量 − 过去 12 个月需求, 0), 0)。'))
blocks.append(p('「呆滞数量」「过剩数量」均为非负整数，加入输出表并与对应的是否呆滞/是否过剩字段相邻放置。'))

blocks.append(h('h3', '2.7.3', '库存标签与标签说明'))
blocks.append(p('库存标签枚举由「呆滞 / 部分呆滞 / 正常」改为「呆滞 / 过剩 / 正常」：是否呆滞 ＝ 是 → 呆滞；否则是否过剩 ＝ 是 → 过剩；其余 → 正常。'))
blocks.append(p('标签说明保留现有计算逻辑不变（替代状态 ＋ 需求状态组合，需求状态四选一必输出其一，按「替代状态 → 需求状态」用英文逗号拼接）。评审另收集了原因代码，本次先列出、逻辑待讨论，暂不参与标签说明计算：'))
blocks.append(table(
    ['原因代码', 'Root Cause', '中文说明'],
    [
        ['RC01', 'Demand Decline', '实际需求持续下降'],
        ['RC02', 'Forecast Overestimation', '需求预测高估'],
        ['RC03', 'MOQ / Pack Size Constraint', '最小采购量或包装倍数限制'],
        ['RC04', 'Excessive Safety Stock', '安全库存设置过高'],
        ['RC05', 'Long Lead Time / Supply Risk', '长交期或供应风险导致提前备货'],
        ['RC06', 'Last Time Buy / Phase-out', '最后一次采购或产品生命周期结束'],
        ['RC07', 'Part Supersession / Engineering Change', '零件替代或工程变更'],
        ['RC08', 'Order Cancellation / Demand Change', '订单取消或一次性需求变化'],
    ], [90, 260, 330]))

blocks.append(h('h3', '2.7.4', '未来 12 周预测'))
blocks.append(p('「未来 8 周预测、到货与库存」精简为「未来 12 周预测」：取常规预测-配件仓库级结果中「第 t 周预测结果」，按配件 ＋ 仓库匹配，存在人工调整结果时优先取人工调整值；按周滚动输出未来第 1～12 周预测值。原「未来第 t 周到货」「未来第 t 周库存」指标本次评审确认移除，不再计算与输出。'))

blocks.append(h('h3', '2.7.5', '输出字段与查询条件'))
blocks.append(p('计算输出由 67 个调整为 59 个：新增过去 3/6/12 个月月均销量、过去 1 年加权月均销量、呆滞数量、过剩数量；删除 8 周到货与 8 周库存指标；预测由 8 周扩展为 12 周。4.2 查询条件同步新增/调整「是否过剩」「呆滞数量」「过剩数量」等筛选项。'))

content = ''.join(blocks)
print('CONTENT LEN', len(content))

# 用 reference-map 保护现有评论
rmpath = '_reviewdoc_refmap.json'
io.open(rmpath, 'w', encoding='utf-8').write(json.dumps(rm, ensure_ascii=False))
args = ['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
        '--doc-format', 'xml', '--content', content, '--block-id', anchor,
        '--reference-map', '@' + rmpath, '--as', 'user']
r = cli(args)
print('UPDATE', json.dumps(r, ensure_ascii=False)[:600])
assert r.get('ok'), r

doc = fetch()
c = doc['content']
print('AFTER REV', doc.get('revision_id'), 'COMMENTS', sorted(doc.get('reference_map', {}).get('comments', {}).keys()))
assert 'seq-marker="2.7"' in c
for kw in ['过去 1 年加权月均销量', '呆滞数量', '过剩数量', 'RC08', '未来 12 周预测', '计算输出由 67 个调整为 59 个']:
    assert kw in c, kw
io.open('_reviewdoc_after.xml', 'w', encoding='utf-8').write(c)
print('DONE')
