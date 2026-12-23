# -*- coding: utf-8 -*-
"""全文按最新 7 行标签对齐：4.2 标签说明枚举、原因代码表说明、3.4 补回 5 条原始表链接。"""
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
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


def esc(t):
    return escape(t, quote=False)


def link(name, sid):
    return '<a href="%s%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (BASE, sid, esc(name))


def replace_p(bid, inner):
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
             '--doc-format', 'xml', '--content', '<p>%s</p>' % inner,
             '--block-id', bid, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  replace', bid[:16], ok, '' if ok else str(d)[:300])
    assert ok, d


# 1) 原因代码表引导段更新
doc = fetch(); c = doc['content']
m = re.search(r'<p id="([^"]+)">[^<]*以下为收集的原因说明[^<]*</p>', c)
assert m
replace_p(m.group(1), esc('以下为收集的原因说明；其中 RC01（需求下降）、RC03（最小采购量或包装倍数限制）已纳入上述标签说明，其余原因待讨论清楚计算逻辑后再加入。'))

# 2) 4.2 标签说明取值范围
doc = fetch(); c = doc['content']
m = re.search(r'<p id="([^"]+)">全部 / 具体标签说明</p>', c)
assert m
ENUM = ('全部 / 过去36个月无需求 / 被替代,过去36个月无需求 / 需求下降 / '
        '最小采购量限制 / 被替代,过去36个月有需求 / 过去36个月有需求 / 正常')
replace_p(m.group(1), esc(ENUM))

# 3) 3.4 补回 5 条原始表链接（按当前文本定位单元格 p id）
TARGETS = [
    ('「过去 N 月销量（N＝3）」÷ 3', link('指标宽表', 'b5B2g9')),
    ('「过去 N 月销量（N＝6）」÷ 6', link('指标宽表', 'b5B2g9')),
    ('「过去 N 月销量（N＝12）」÷ 12', link('指标宽表', 'b5B2g9')),
    ('汇总近 12 个月销量', link('替代后历史销量表', '2gVfdJ') + ' '),
    ('汇总近 36 个月销量', link('替代后历史销量表', '2gVfdJ') + ' '),
]
for prefix, pref_link in TARGETS:
    doc = fetch(); c = doc['content']
    i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
    seg = c[i:j]
    m = re.search(r'<p id="([^"]+)">([^<]*%s[^<]*)</p>' % re.escape(prefix), seg)
    assert m, ('not found', prefix)
    if '<a href' in m.group(2):
        print('  already linked:', prefix)
        continue
    replace_p(m.group(1), pref_link + esc(m.group(2)))

# 终检
doc = fetch(); c = doc['content']
io.open('_m_now11.xml', 'w', encoding='utf-8').write(c)
print('REV', doc.get('revision_id'))
seg34 = c[c.find('seq-marker="3.4"'):c.find('seq-marker="3.5"')]
m34 = re.search(r'<table\b.*?</table>', seg34, re.S).group(0)
print('3.4 links', m34.count('<a href='), 'rows', len(re.findall(r'<tr', m34)) - 1)
mm = re.search(r'全部 / 过去36个月无需求[^<]*', c)
print('4.2 enum:', mm.group(0) if mm else None)
print('DONE')
