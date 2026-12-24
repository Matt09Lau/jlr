# -*- coding: utf-8 -*-
"""4.1 配图：插新图 + 删旧图（block_replace 换图返回 1011 时的稳妥路径）"""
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
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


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
assert m, 'old img not found'
old_id = m.group(1)
h = re.search(r'<h2 id="([^"]+)"[^>]*seq-marker="4.1"', c)
assert h, '4.1 heading not found'
h_id = h.group(1)
print('OLD_IMG', old_id, 'HEADING', h_id)

new_img = '<img path="@./stock_alert_fc_prefix_20261224.png" width="2200" height="1150" align="center" caption="分仓级库存短缺与过量预警展示页&#xA;"/>'
d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--doc-format', 'xml', '--content', new_img,
         '--block-id', h_id, '--as', 'user'])
print('INSERT', d.get('ok'), (d.get('data') or {}).get('result'), str(d)[:400] if not d.get('ok') else '')
assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), d

doc2 = fetch()
c2 = doc2['content']
i2 = c2.find('seq-marker="4.1"')
j2 = c2.find('seq-marker="4.2"')
imgs = re.findall(r'<img id="([^"]+)"[^>]*name="([^"]+)"[^>]*>', c2[i2:j2])
print('IMGS_NOW', imgs)
assert len(imgs) == 2, imgs
new_id = [x[0] for x in imgs if x[1] != 'stock_alert_review_20261222.png']
assert len(new_id) == 1, imgs
assert old_id in [x[0] for x in imgs]

d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--block-id', old_id, '--as', 'user'])
print('DELETE', d.get('ok'), (d.get('data') or {}).get('result'), str(d)[:400] if not d.get('ok') else '')
assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), d

doc3 = fetch()
i3 = doc3['content'].find('seq-marker="4.1"')
j3 = doc3['content'].find('seq-marker="4.2"')
print('FINAL', re.findall(r'<img[^>]*>', doc3['content'][i3:j3])[0][:320])
print('REV', doc3.get('revision_id'))
