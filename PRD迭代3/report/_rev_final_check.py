import json, subprocess, re, html, os
import _review_lib as L

doc = L.fetch('_rev_final.xml')
c = doc['content']
print('REV', doc['revision_id'])

def sec(a, b):
    i = c.find('seq-marker="' + a + '"')
    j = c.find('seq-marker="' + b + '"', i + 1)
    return c[i:j]

def text(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', s)))

# 1. 3.3.1
s = text(sec('3.3.1.1', '3.3.1.2'))
for kw in ['过去1年加权月均销量', '0.5 × 过去3个月月均销量', '0.3 × 过去6个月月均销量', '0.2 × 过去12个月月均销量',
           '预期库存月数', '可用月数']:
    assert kw in s, ('331', kw)
assert '过去3个月均销量值' not in s
print('OK 3.3.1')

# 2. 3.3.2.1/2.2/2.3
s1 = text(sec('3.3.2.1', '3.3.2.2'))
for kw in ['是否呆滞', '呆滞数量', '可用库存数量', '36个月内新件 ＝ 否']:
    assert kw in s1, ('321', kw)
s2 = text(sec('3.3.2.2', '3.3.2.3'))
for kw in ['是否过剩', '过剩数量', '可用月数 ＞ 12个月', '是否一次买断 ＝ 否']:
    assert kw in s2, ('322', kw)
assert '<del>部分呆滞判断</del>' in sec('3.3.2.2', '3.3.2.3')  # 评审删除线保留
s3 = text(sec('3.3.2.3', '3.3.2.4'))
assert '过剩' in s3 and '是否过剩 ＝ 是' in s3
assert '<del>' in sec('3.3.2.3', '3.3.2.4') or '部分呆滞' not in s3
print('OK 3.3.2.1-3')

# 3. 3.3.2.4 原因代码
s4 = sec('3.3.2.4', '3.3.3')
t4 = text(s4)
for kw in ['原因代码', '待讨论', 'RC01', 'RC08', 'Demand Decline', '实际需求持续下降']:
    assert kw in t4, ('324', kw)
assert len(re.findall(r'RC0[1-8]', t4)) >= 8
print('OK 3.3.2.4 RC')

# 4. 3.3.4
s5 = text(sec('3.3.4', '3.4'))
for kw in ['未来 12 周预测', '未来第 1～12 周预测值', '移除']:
    assert kw in s5, ('334', kw)
assert '未来 8 周预测' not in s5 and '8周的调拨计划' not in s5
print('OK 3.3.4')

# 5. 3.4
t, frag = L.get_table(c, '3.4', '3.5')
rows = L.parse_table(frag)
assert len(rows) == 59 and rows[0][0] == '1' and rows[-1][0] == '59'
names = [r[1] for r in rows]
for kw in ['过去3个月月均销量','过去6个月月均销量','过去12个月月均销量','过去1年加权月均销量',
           '呆滞数量','过剩数量','是否过剩','未来第12周预测']:
    assert kw in names, ('34', kw)
assert '是否部分呆滞' not in names and '库存过量数量' not in names
assert not any('周到货' in n or '周库存' in n for n in names)
print('OK 3.4 fields', len(names))

# 6. 4.2
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:]); ts=i+m.start(); te=c.find('</table>',ts)+8
r42 = L.parse_table(c[ts:te])
n42 = [x[0] for x in r42]
for kw in ['呆滞数量','是否过剩','过剩数量']:
    assert kw in n42, ('42', kw)
assert '是否部分呆滞' not in n42
print('OK 4.2 filters', len(n42))

# 7. 配图
s41 = sec('4.1', '4.2')
assert 'stock_alert_review_20261222' in s41
print('OK 4.1 image')

# 8. 评论实体（drive API）
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
r = subprocess.run([NODE, RUNJS, 'drive', '+list-comments', '--token', L.DOC, '--type', 'wiki', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)
cnt = d['data']['count']
print('COMMENTS_ENTITY', cnt)
assert cnt == 14, '评论实体数量不对'
print('ALL CHECKS PASSED')
