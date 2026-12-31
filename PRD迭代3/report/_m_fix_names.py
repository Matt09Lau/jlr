# -*- coding: utf-8 -*-
"""统一 3.3.3 中的字段名（再订购点/目标库存/风控线 -> 最新件…）；修正 4.2 呆滞数量录入方式与标签说明枚举说明。"""
import re, json, subprocess, io

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


EDITS = [
    ('doxcnp0pNReUANa1RE6705eX7Gf', '<p>&lt; 本报表.最新件订购点</p>'),
    ('doxcnh5n3xDeZRZado13IKW5NPb', '<p>&gt; 本报表.最新件目标库存</p>'),
    ('doxcnzy4VyM01NBBzfk2qFkoIth', '<p>本报表.最新件最低风控线 ≤ 本报表.预期库存数量 ≤ 本报表.最新件最高风控线</p>'),
    ('doxcnqbPFRJw5AuOlY07MujwLif', '<p>&lt; 本报表.最新件订购点</p>'),
    ('doxcni9KIvKueqKs2hpfKRimgfb', '<p>&gt; 本报表.最新件目标库存</p>'),
    ('doxcnVKcDGDNdgoq6ues1JO5zS9', '<p>本报表.最新件最低风控线 ≤ 本报表.可用库存数量 ≤ 本报表.最新件最高风控线</p>'),
    ('doxcn21unZ1zHRkN58Zw2MWriog', '<p><b>输出字段：</b>预期库存预警（高库存预警 / 低库存预警 / 预期库存正常）</p>'),
    ('doxcnKzd7A50i2P0hkGvSaMQm6d', '<p>数值输入（≥）</p>'),
    ('doxcnBu9pLg8A8a3u6Pb6N1S7uf',
     '<p>全部 / 正常 / 过去36个月无需求 / 过去12个月无需求 / 库存深度超过12个月 / '
     '被替代（含所有以「被替代,」开头的取值） / 被替代,正常 / 被替代,过去36个月无需求 / '
     '被替代,过去12个月无需求 / 被替代,库存深度超过12个月</p>'),
]

doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))
for bid, content in EDITS:
    assert ('id="%s"' % bid) in c, bid
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
             '--content', content, '--block-id', bid, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', bid[:14], '->', ok)
    assert ok, d
    doc = fetch()
    c = doc['content']

doc = fetch()
c = doc['content']
print('AFTER REV', doc.get('revision_id'))
for kw in ['最新件订购点', '最新件目标库存', '最新件最低风控线', '最新件最高风控线', '被替代（含所有以', '数值输入（≥）']:
    print('  has', kw, kw in c)
print('old names:', c.count('再订购点'), c.count('本报表.目标库存'), c.count('本报表.最高风控线'), c.count('本报表.最低风控线'))
print('COMMENTS', list(doc.get('reference_map', {}).get('comments', {}).keys()))
io.open('_m_after_names.xml', 'w', encoding='utf-8').write(c)
print('DONE')
