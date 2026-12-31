import json, subprocess, re, html, io
import xml.etree.ElementTree as ET
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'], capture_output=True, text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)['data']['document']; c = d['content']
print('REV', d['revision_id'], 'COMMENTS', list(d.get('reference_map', {}).get('comments', {}).keys()))
# 3.4 字段顺序
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
m = re.search(r'<table id="[^"]+"[^>]*>.*?</table>', c[i:j], re.S)
tb = ET.fromstring(m.group(0))
rows = [''.join(p.itertext()).strip() for tr in tb.iter('tr') for p in tr.findall('td/p')]
names = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb.iter('tr')]
names = [x[1] for x in names if x and x[0].isdigit()]
k = names.index('未来第1周预测')
print('3.4 fields', len(names), 'before w1:', names[k-2:k])
assert len(names) == 67 and names[k-2:k] == ['36个月内新件', '是否一次买断']
# 4.1 图
i = c.find('seq-marker="4.1"'); j = c.find('seq-marker="4.2"')
img = re.search(r'<img[^>]*>', c[i:j]).group(0)
print('4.1 IMG', re.search(r'name="([^"]+)"', img).group(1), '| caption', re.search(r'caption="([^"]*)"', img).group(1)[:60])
assert 'stock_alert_newfields' in img
# &#xA; 是飞书 XML 对换行的标准转义，显示时正常，无需排除
# 4.2 两筛选项
i = c.find('seq-marker="4.2"')
s42 = c[i:]
print('4.2 has new filters', '36个月内新件' in s42 and '是否一次买断' in s42)
assert '36个月内新件' in s42 and '是否一次买断' in s42
print('ALL CHECKS PASS')
