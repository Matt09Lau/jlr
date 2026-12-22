# -*- coding: utf-8 -*-
"""替换 PRD 4.1 展示配图为带新字段的设计稿截图。"""
import json, subprocess, io, re, shutil, os

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
SHOT = r'D:/数策/捷豹路虎项目/PRD迭代3/_shot/stock_alert_newfields_20261222.png'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok')
    return d['data']['document']


# 复制截图到 report 目录（CLI 用相对路径 @./）
dst = os.path.join(BASE, 'stock_alert_newfields_20261222.png')
shutil.copy(SHOT, dst)
print('copied shot', os.path.getsize(dst))

doc = fetch(); c = doc['content']
i = c.find('seq-marker="4.1"'); j = c.find('seq-marker="4.2"')
s = c[i:j]
m = re.search(r'<img id="([^"]+)"[^>]*>', s)
assert m, 'no img in 4.1'
imgid = m.group(1)
old = m.group(0)
print('IMG', imgid)
print('OLD', old[:300])

content = ('<img path="@./stock_alert_newfields_20261222.png" width="2200" height="1150" '
           'align="center" caption="库存短缺与过量预警展示页：查询条件与输出字段新增「36个月内新件」「是否一次买断」"/>')
d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
         '--doc-format', 'xml', '--content', content, '--block-id', imgid, '--as', 'user'])
print('UPDATE', json.dumps(d, ensure_ascii=False)[:400])
assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')

# 回读校验
doc = fetch(); c2 = doc['content']
rm = doc.get('reference_map', {}).get('comments', {})
print('REV', doc.get('revision_id'), 'COMMENTS', list(rm.keys()))
i = c2.find('seq-marker="4.1"'); j = c2.find('seq-marker="4.2"')
s2 = c2[i:j]
for k, v in rm.items():
    mm = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = mm.group(1) if mm else '?'
    print('  ', k, 'anchor', bid[:14], 'present', bid in c2); assert bid in c2
m2 = re.search(r'<img id="([^"]+)"[^>]*>', s2)
print('NEW IMG TAG', m2.group(0)[:400])
assert '新字段' in m2.group(0) or 'stock_alert_newfields' in m2.group(0) or m2.group(1) != imgid
print('IMAGE DONE')
