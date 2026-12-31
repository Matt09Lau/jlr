# -*- coding: utf-8 -*-
import json, subprocess, io, re, html
import xml.etree.ElementTree as ET

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'

r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'], capture_output=True, text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)['data']['document']
c = d['content']
io.open('_wiki_move_fields_before.xml', 'w', encoding='utf-8').write(c)
print('REV', d['revision_id'], 'COMMENTS', list(d.get('reference_map', {}).get('comments', {}).keys()))

# 3.4 字段顺序
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
m = re.search(r'<table id="([^"]+)"', c[i:j])
ts = i + m.start(); te = c.find('</table>', ts) + 8
tb = ET.fromstring(c[ts:te])
rows = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb.iter('tr')]
rows = [x for x in rows if x]
print('\n=== 3.4 table', m.group(1), 'rows', len(rows), '===')
for x in rows:
    if x[0] in ('39','40','41','42','43','66','67') or '未来第1周预测' in x[1] or '新件' in x[1] or '买断' in x[1]:
        print('  ', x[0], x[1])

# PRD 中所有图片
print('\n=== PRD IMAGES ===')
for mm in re.finditer(r'<img[^>]*>', c):
    tag = mm.group(0)
    bid = re.search(r'id="([^"]+)"', tag)
    cap = re.search(r'caption="([^"]*)"', tag)
    # 所在章节
    pre = c[:mm.start()]
    markers = re.findall(r'seq-marker="([^"]+)"', pre)
    print('  img', bid.group(1)[:12] if bid else '?', '| marker', markers[-1] if markers else '?', '| cap', (cap.group(1)[:60] if cap else ''))
