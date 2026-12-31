import json, subprocess, io, re, html
import xml.etree.ElementTree as ET
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'], capture_output=True, text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)['data']['document']; c = d['content']
io.open('_wiki_status_combo_final.xml', 'w', encoding='utf-8').write(c)
print('REV', d['revision_id'], 'COMMENTS', list(d.get('reference_map', {}).get('comments', {}).keys()))
i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.3"'); s = c[i:j]
print('\n=== 3.3.2.4 文本 ===')
print(html.unescape(re.sub('<[^>]+>', ' ', s))[:1400])
print('\n=== 表格 ===')
for n, m in enumerate(re.finditer(r'<table id="([^"]+)"[^>]*>.*?</table>', s, re.S)):
    tb = ET.fromstring(m.group(0)); print(' table', n + 1, m.group(1))
    for tr in tb.iter('tr'):
        vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
        if vals: print('   ', vals)
# 断言：表格里不得有活动/曾经有活动/过去36个月有需求
tbl_text = ''.join(re.sub('<[^>]+>', '', m.group(0)) for m in re.finditer(r'<table id="[^"]+"[^>]*>.*?</table>', s, re.S))
for kw in ['曾经有活动', '过去36个月有需求', '活动状态']:
    print('  table removed', kw, kw not in tbl_text); assert kw not in tbl_text
for kw in ['被替代,过去36个月无需求', '被替代,过去12个月无需求', '被替代,库存深度超过36个月', '被替代,正常', '正常']:
    print('  table has', kw, kw in tbl_text); assert kw in tbl_text
print('CHECK DONE')
