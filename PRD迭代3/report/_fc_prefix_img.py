# -*- coding: utf-8 -*-
"""4.1 配图：替换为分仓级前缀版设计稿截图 + 同步 caption"""
import json, subprocess, re

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:400], 'err': r.stderr[:200]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


doc = fetch()
c = doc['content']
i = c.find('seq-marker="4.1"')
j = c.find('seq-marker="4.2"')
m = re.search(r'<img id="([^"]+)"[^>]*>', c[i:j])
assert m, 'img not found'
imgid = m.group(0)
print('OLD', imgid[:220])
content = ('<img path="@./stock_alert_fc_prefix_20261224.png" width="2200" height="1150" '
           'align="center" caption="分仓级库存短缺与过量预警展示页"/>')
d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
         '--doc-format', 'xml', '--content', content, '--block-id', imgid,
         '--as', 'user'])
print('UPDATE', d.get('ok'), (d.get('data') or {}).get('result'), str(d)[:300] if not d.get('ok') else '')
assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), d
doc = fetch()
c2 = doc['content']
i2 = c2.find('seq-marker="4.1"')
j2 = c2.find('seq-marker="4.2"')
m2 = re.search(r'<img[^>]*>', c2[i2:j2])
print('REV', doc.get('revision_id'))
print('NEW', m2.group(0)[:300] if m2 else 'NONE')
