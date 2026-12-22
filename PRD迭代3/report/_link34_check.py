# -*- coding: utf-8 -*-
"""全文一致性检查：3.4 字段顺序 vs 设计稿列顺序 vs 4.1 配图。"""
import io
import re
import json
import xml.etree.ElementTree as ET

# --- PRD 3.4 字段顺序 ---
c = io.open('_link34_after.xml', encoding='utf-8').read()
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
s = c[i:j]
ts = s.find('<table id='); te = s.find('</table>') + 8
tb = ET.fromstring(s[ts:te])
prd = []
for tr in tb.iter('tr'):
    tds = tr.findall('td')
    if len(tds) >= 2:
        prd.append(''.join(tds[1].itertext()).strip())
print('PRD 3.4 字段数', len(prd))

# --- 设计稿列顺序 ---
p = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
h = open(p, 'rb').read()[3:].decode('utf-8')
m = re.search(r'const saColumns = (\[.*?\]);\s*\n', h, re.S)
if not m:
    # 尝试更宽松
    idx = h.find('const saColumns')
    seg = h[idx:idx + 12000]
    titles = re.findall(r'"title"\s*:\s*"([^"]+)"', seg)
else:
    titles = re.findall(r'"title"\s*:\s*"([^"]+)"', m.group(1))
print('设计稿列数', len(titles))

# 对齐比较（去掉序号/差异命名）
def norm(x):
    return re.sub(r'[\s（）()]', '', x)

pn = [norm(x) for x in prd]
dn = [norm(x) for x in titles]
print('\n=== 逐位对比（前70）===')
diff = 0
for k in range(max(len(pn), len(dn))):
    a = pn[k] if k < len(pn) else '-'
    b = dn[k] if k < len(dn) else '-'
    mark = '' if a == b else '  <<< DIFF'
    if mark: diff += 1
    print('%2d PRD=%-22s MOCK=%-22s%s' % (k + 1, a[:20], b[:20], mark))
print('DIFF COUNT', diff)
