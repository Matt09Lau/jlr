import json, subprocess, io, re, html
import xml.etree.ElementTree as ET

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'

r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC,
                    '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)['data']['document']
c = d['content']
io.open('_wiki_probe3.xml', 'w', encoding='utf-8').write(c)
print('REV', d.get('revision_id'))
for k, v in d.get('reference_map', {}).get('comments', {}).items():
    m = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    print('  comment', k, m.group(1)[:14] if m else '?')

# 3.3.2.4 顶层块
i = c.find('seq-marker="3.3.2.4"')
j = c.find('seq-marker="3.3.3"')
seg = c[i:j]
print('\n=== 3.3.2.4 blocks ===')
for m in re.finditer(r'<(p|table) id="([^"]+)"[^>]*>', seg):
    print(' ', m.group(1), m.group(2))
print('\n=== 3.3.2.4 text ===')
print(html.unescape(re.sub('<[^>]+>', ' ', seg))[:1800])

# 各表行
for n, m in enumerate(re.finditer(r'<table id="([^"]+)"[^>]*>.*?</table>', seg, re.S)):
    tb = ET.fromstring(m.group(0))
    print('\n  table', n + 1, m.group(1))
    for tr in tb.iter('tr'):
        vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
        if vals:
            print('    ', vals)

# 4.2 标签说明行
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:])
t42 = m.group(1)
ts = i + m.start()
te = c.find('</table>', ts) + 8
tb = ET.fromstring(c[ts:te])
print('\n=== 4.2 table', t42, '===')
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals and vals[0] == '标签说明':
        print('  标签说明:', vals)
