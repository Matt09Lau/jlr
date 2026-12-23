# -*- coding: utf-8 -*-
"""3.3.2.4 标签说明：按用户最新 7 行标签完善表格（序号 1..7、可编码条件、优先级、源表链接），
并在表后补充新增 2 个标签（需求下降 / 最小采购量限制）的计算案例；保留用户引导段与原因代码表。"""
import io, re, json, subprocess
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
BASE = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet='


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=WD)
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


def link(name, sid):
    return '<a href="%s%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (BASE, sid, esc(name))


def op(command, content, bid):
    d = cli(['docs', '+update', '--doc', DOC, '--command', command,
             '--doc-format', 'xml', '--content', content, '--block-id', bid, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(' ', command, bid[:16], '->', ok, '' if ok else str(d)[:300])
    assert ok, d


# 用户最新 7 行标签，判断逻辑按可编码口径补齐
ROWS = [
    ('1', '呆滞', '过去36个月无需求',
     '库存标签 = 呆滞 且 未被替代'),
    ('2', '呆滞', '被替代,过去36个月无需求',
     '库存标签 = 呆滞 且 被替代'),
    ('3', '过剩', '需求下降',
     '优先级 1（同时命中多条时取最小）：库存标签 = 过剩 且 过去12个月需求 ＞ 0 且 过去12个月需求 ≤ 前12个月需求 × 50%；'
     '前12个月需求 ＝ ' + link('替代后历史销量表', '2gVfdJ') + ' 近第 13~24 个月销量合计（按配件实际销量，不汇总到最新件）；前12个月需求 = 0 时不适用'),
    ('4', '过剩', '最小采购量限制',
     '优先级 2：库存标签 = 过剩 且 MOQ ＞ 可用库存数量；MOQ 取 ' + link('供应商物料表', '18gmln') + '.min_order_qty'),
    ('5', '过剩', '被替代,过去36个月有需求',
     '优先级 3：库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 被替代'),
    ('6', '过剩', '过去36个月有需求',
     '优先级 4（兜底）：库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 未被替代'),
    ('7', '正常', '正常',
     '库存标签 = 正常'),
]
SPAN = {'呆滞': 2, '过剩': 4}


def build_main():
    cols = '<colgroup><col width="50"/><col width="96"/><col width="210"/><col width="480"/></colgroup>'
    th = ('<thead><tr>' + ''.join(
        '<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x)
        for x in ['序号', '库存标签', '标签说明（字段取值）', '判断逻辑']) + '</tr></thead>')
    trs = []
    seen = set()
    for seq, grp, val, cond in ROWS:
        tds = ['<td vertical-align="top"><p>%s</p></td>' % esc(seq)]
        if grp in SPAN:
            if grp not in seen:
                seen.add(grp)
                tds.append('<td rowspan="%d" vertical-align="middle"><p>%s</p></td>' % (SPAN[grp], esc(grp)))
        else:
            tds.append('<td vertical-align="top"><p>%s</p></td>' % esc(grp))
        tds.append('<td vertical-align="top"><p>%s</p></td>' % esc(val))
        tds.append('<td vertical-align="top"><p>%s</p></td>' % cond)
        trs.append('<tr>' + ''.join(tds) + '</tr>')
    return '<table>%s%s<tbody>%s</tbody></table>' % (cols, th, ''.join(trs))


CASES = [
    ('案例 1', '需求下降',
     '配件号 LR011123；过去12个月需求 = 120；前12个月需求 = 300（近第 13~24 个月销量）；'
     '近第 25~36 个月销量 = 20；可用库存数量 = 600；过去1年加权月均销量 = 10；是否有活动 = 否；是否一次买断 = 否',
     '① 过去36个月需求 = 120 + 300 + 20 = 440 ＞ 0；可用月数 = 600 ÷ 10 = 60 ＞ 12 → 是否过剩 = 是；'
     '② 120 ÷ 300 = 40% ≤ 50%（环比下降 60% ≥ 50%），命中优先级 1',
     '需求下降'),
    ('案例 2', '最小采购量限制',
     '配件号 LR098763；MOQ = 500；可用库存数量 = 200；过去12个月需求 = 96；前12个月需求 = 150；'
     '近第 25~36 个月销量 = 20；过去1年加权月均销量 = 8；是否有活动 = 否；是否一次买断 = 否',
     '① 过去36个月需求 = 96 + 150 + 20 = 266 ＞ 0；可用月数 = 200 ÷ 8 = 25 ＞ 12 → 是否过剩 = 是；'
     '② 96 ÷ 150 = 64% ＞ 50%，不命中需求下降；③ MOQ 500 ＞ 可用库存 200，命中优先级 2',
     '最小采购量限制'),
    ('案例 3', '需求下降（双命中取优先级）',
     '配件号 LR077120；MOQ = 800；可用库存数量 = 300；过去12个月需求 = 60；前12个月需求 = 200；'
     '近第 25~36 个月销量 = 40；过去1年加权月均销量 = 6；是否有活动 = 否；是否一次买断 = 否',
     '① 过去36个月需求 = 60 + 200 + 40 = 300 ＞ 0；可用月数 = 300 ÷ 6 = 50 ＞ 12 → 是否过剩 = 是；'
     '② 60 ÷ 200 = 30% ≤ 50%，命中优先级 1；③ MOQ 800 ＞ 可用库存 300，同时命中优先级 2 → 取优先级 1',
     '需求下降'),
]


def build_cases():
    cols = '<colgroup><col width="60"/><col width="120"/><col width="260"/><col width="380"/><col width="110"/></colgroup>'
    th = ('<thead><tr>' + ''.join(
        '<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x)
        for x in ['案例', '目标标签', '关键输入', '计算过程', '输出（标签说明）']) + '</tr></thead>')
    trs = []
    for c, goal, inp, calc, out in CASES:
        trs.append('<tr>' + ''.join('<td vertical-align="top"><p>%s</p></td>' % esc(x)
                                   for x in [c, goal, inp, calc, out]) + '</tr>')
    return '<table>%s%s<tbody>%s</tbody></table>' % (cols, th, ''.join(trs))


doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))
i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.3"')
seg = c[i:j]
m_intro = re.search(r'<p id="([^"]+)">([^<]*被替代的判断逻辑[^<]*)</p>', seg)
m_tbl = re.search(r'<table id="([^"]+)"', seg)
m_rc = re.search(r'<p id="([^"]+)">([^<]*以下为收集的原因说明[^<]*)</p>', seg)
assert m_intro and m_tbl and m_rc
INTRO_ID, OLD_TID, RC_ID = m_intro.group(1), m_tbl.group(1), m_rc.group(1)
print('INTRO', INTRO_ID, 'OLD_TBL', OLD_TID, 'RC_INTRO', RC_ID)

# 1) 在用户引导段后插新主表
op('block_insert_after', build_main(), INTRO_ID)

# 2) 定位新主表，在其后插案例表，再插案例标题段（two inserts -> title before cases）
doc = fetch(); c = doc['content']
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
tids = re.findall(r'<table id="([^"]+)"', seg)
print('tables after main insert:', tids)
NEW_TID = [t for t in tids if t != OLD_TID][0]
op('block_insert_after', build_cases(), NEW_TID)
op('block_insert_after', '<p><b>新增标签计算案例</b></p>', NEW_TID)

# 3) 删除旧主表与空段
doc = fetch(); c = doc['content']
for bid in [OLD_TID, 'YZMid0cTSovWh3xkjmxcTSgnnDh']:
    if ('id="%s"' % bid) in c:
        op('block_delete', '', bid)

# 4) 校验
doc = fetch(); c = doc['content']
io.open('_m_now10.xml', 'w', encoding='utf-8').write(c)
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
tabs = re.findall(r'<table\b.*?</table>', seg, re.S)
print('AFTER REV', doc.get('revision_id'), 'tables', len(tabs))
for k, t in enumerate(tabs):
    trs = re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S)
    print('  table', k, 'rows', len(trs), 'links', t.count('<a href='))
    for tr in trs:
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)
        print('    ', [' '.join(re.sub(r'<[^>]+>', '', x).split())[:70] for x in cells])
print('DONE')
