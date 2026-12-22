# -*- coding: utf-8 -*-
import io
import re
import json
import subprocess
import xml.etree.ElementTree as ET

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
MOCK = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'

r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
                    '--doc-format', 'xml', '--as', 'user'], capture_output=True, text=True, encoding='utf-8', errors='replace')
doc = json.loads(r.stdout)['data']['document']
c = doc['content']
io.open('_link34_verified.xml', 'w', encoding='utf-8').write(c)
print('REV', doc['revision_id'])

# 1. 3.4 链接
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
s = c[i:j]
links = re.findall(r'<a href="([^"]+)"', s)
print('1) 3.4 链接数', len(links), '合法', all('sheet=' in x for x in links))
assert len(links) == 43 and all('sheet=' in x for x in links)

# 2. 3.4 字段 59 + 顺序 = 设计稿
ts = s.find('<table id='); te = s.find('</table>', ts) + 8
tb = ET.fromstring(s[ts:te])
prd = [''.join(td.itertext()).strip() for tr in tb.iter('tr') for td in tr.findall('td')[:2][1:2]]
mock = open(MOCK, 'rb').read()[3:].decode('utf-8')
mtitles = re.findall(r'"title"\s*:\s*"([^"]+)"', mock[mock.find('const saColumns'):mock.find('const saColumns') + 12000])
norm = lambda x: re.sub(r'[\s（）()]', '', x)
print('2) PRD字段', len(prd), '设计稿列', len(mtitles), '顺序一致', [norm(x) for x in prd] == [norm(x) for x in mtitles])
assert len(prd) == 59 and [norm(x) for x in prd] == [norm(x) for x in mtitles]

# 3. 口径统一
i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.3"')
s24 = c[i:j]
print('3) 3.3.2.4 表数', len(re.findall(r'<table id=', s24)),
      '| 36个月残留', s24.count('库存深度超过36个月'),
      '| >36残留', ('预期库存月数 ＞ 36' in s24),
      '| >12存在', ('预期库存月数 ＞ 12' in s24))
assert len(re.findall(r'<table id=', s24)) == 3
assert s24.count('库存深度超过36个月') == 0
assert '预期库存月数 ＞ 36' not in s24

# 4. 配图
i = c.find('seq-marker="4.1"'); j = c.find('seq-marker="4.2"')
imgs = re.findall(r'<img[^>]*>', c[i:j])
print('4) 4.1 配图', [re.search(r'name="([^"]+)"', x).group(1) if 'name=' in x else '?' for x in imgs])
assert imgs and 'review' in imgs[0]

# 5. 评论实体
r = subprocess.run([NODE, RUNJS, 'drive', '+list-comments', '--token', DOC, '--type', 'wiki', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
cm = json.loads(r.stdout)['data']
print('5) 评论实体', cm['count'])
assert cm['count'] == 14

print('ALL PASS')
