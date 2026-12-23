# -*- coding: utf-8 -*-
"""修正 3.3.2.4 主表第 7 行（正常组单元格补齐），保持案例表顺序。"""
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
        return {'ok': False, 'raw': r.stdout[:500]}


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
    print(' ', command, bid[:16], ok, '' if ok else str(d)[:300])
    assert ok, d


ROWS = [
    ('1', '呆滞', '过去36个月无需求', '库存标签 = 呆滞 且 未被替代'),
    ('2', '呆滞', '被替代,过去36个月无需求', '库存标签 = 呆滞 且 被替代'),
    ('3', '过剩', '需求下降',
     '优先级 1（同时命中多条时取最小）：库存标签 = 过剩 且 过去12个月需求 ＞ 0 且 过去12个月需求 ≤ 前12个月需求 × 50%；'
     '前12个月需求 ＝ ' + link('替代后历史销量表', '2gVfdJ') +
     ' 近第 13~24 个月销量合计（按配件实际销量，不汇总到最新件）；前12个月需求 = 0 时不适用'),
    ('4', '过剩', '最小采购量限制',
     '优先级 2：库存标签 = 过剩 且 MOQ ＞ 可用库存数量；MOQ 取 ' +
     link('供应商物料表', '18gmln') + '.min_order_qty'),
    ('5', '过剩', '被替代,过去36个月有需求', '优先级 3：库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 被替代'),
    ('6', '过剩', '过去36个月有需求', '优先级 4（兜底）：库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 未被替代'),
    ('7', '正常', '正常', '库存标签 = 正常'),
]
SPAN = {'呆滞': 2, '过剩': 4}


def build_main():
    cols = '<colgroup><col width="50"/><col width="96"/><col width="210"/><col width="480"/></colgroup>'
    th = '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x)
                                for x in ['序号', '库存标签', '标签说明（字段取值）', '判断逻辑']) + '</tr></thead>'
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


doc = fetch(); c = doc['content']
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
INTRO = re.search(r'<p id="([^"]+)">[^<]*被替代的判断逻辑', seg).group(1)
OLD = 'doxcnveljAiYtlKbP9kIixaFPLe'
assert ('id="%s"' % OLD) in c
op('block_insert_after', build_main(), INTRO)
doc = fetch(); c = doc['content']
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
tids = re.findall(r'<table id="([^"]+)"', seg)
print('tables', tids)
new = [t for t in tids if t != OLD and t != 'doxcngLHFakzNMtdOG6liww4Se2'][0]
op('block_delete', '', OLD)

doc = fetch(); c = doc['content']
io.open('_m_now10.xml', 'w', encoding='utf-8').write(c)
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
tabs = re.findall(r'<table\b.*?</table>', seg, re.S)
print('REV', doc.get('revision_id'), 'tables', len(tabs))
for k, t in enumerate(tabs):
    trs = re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S)
    print(' table', k, 'rows', len(trs), 'links', t.count('<a href='))
    for tr in trs:
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)
        print('   ', [' '.join(re.sub(r'<[^>]+>', '', x).split())[:60] for x in cells])
print('BLOCK ORDER:', re.findall(r'<(h4|p|table)\b', seg))
print('DONE')
