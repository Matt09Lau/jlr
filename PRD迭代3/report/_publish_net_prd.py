# -*- coding: utf-8 -*-
"""发布《全网级库存短缺与过量预警》正文到飞书并内嵌两张计算实例电子表格。"""
import io, re, json, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'
TK, SID1, SID2 = [x.strip() for x in io.open('_net_sheet_token.txt', encoding='utf-8').read().split('\n')[:3]]

def cli(args, stdin=None):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try: return json.loads(r.stdout)
    except Exception: return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}

def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']

# 1. overwrite 正文
xml = io.open('_net_prd.xml', encoding='utf-8').read()
d = cli(['docs', '+update', '--doc', DOC, '--command', 'overwrite', '--doc-format', 'xml',
         '--content', '@_net_prd.xml', '--as', 'user'])
print('OVERWRITE', d.get('ok'), (d.get('data') or {}).get('result'), str(d)[:250])
assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), d

doc = fetch(); c = doc['content']
print('REV', doc.get('revision_id'), 'len', len(c), 'tables', c.count('<table'), 'sheets', c.count('<sheet'))
io.open('_net_after_overwrite.xml', 'w', encoding='utf-8').write(c)

# 2. 逐张插入 <sheet>（一次一个，避免串表）
anchors = [
    ('以配件 LR062541、计算日期 2026/12/04、全网可用库存 200、全网预期库存 280、未来 12 个月全网预测为例', SID1, '库存深度预测扣减实例'),
    ('以 2 个具体配件展示全网报表最终字段', SID2, '全网报表字段实例'),
]
for anchor_text, sid, label in anchors:
    doc = fetch(); c = doc['content']
    m = re.search(r'<p id="([^"]+)">[^<]*' + re.escape(anchor_text[:20]), c)
    assert m, ('anchor not found', anchor_text[:20])
    bid = m.group(1)
    content = '<sheet sheet-id="%s" token="%s"/>' % (sid, TK)
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
             '--content', content, '--block-id', bid, '--as', 'user'])
    print('INSERT', label, d.get('ok'), (d.get('data') or {}).get('result'), str(d)[:200])
    assert d.get('ok'), d

doc = fetch(); c = doc['content']
io.open('_net_final.xml', 'w', encoding='utf-8').write(c)
print('FINAL REV', doc.get('revision_id'), 'len', len(c), 'tables', c.count('<table'), 'sheets', c.count('<sheet'))
for m in re.finditer(r'<sheet[^>]*>', c):
    print('  SHEET:', m.group(0))
