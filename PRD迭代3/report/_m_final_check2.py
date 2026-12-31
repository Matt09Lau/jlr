# -*- coding: utf-8 -*-
import io, re, json, subprocess
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC='Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
def cli(a):
    r=subprocess.run([NODE,RUNJS]+a,capture_output=True,text=True,encoding='utf-8',errors='replace')
    try: return json.loads(r.stdout)
    except Exception: return {'ok':False,'raw':r.stdout[:300]}
d=cli(['docs','+fetch','--doc',DOC,'--detail','with-ids','--doc-format','xml','--as','user'])
doc=d['data']['document']; c=doc['content']
io.open('_m_final2.xml','w',encoding='utf-8').write(c)
print('REV', doc.get('revision_id'))
def txt(x): return re.sub(r'<[^>]+>','',x).strip()

# 1) 3.3.2.4
i=c.find('seq-marker="3.3.2.4"'); j=c.find('seq-marker="3.3.2.5"')
seg=c[i:j]
trs=re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S)
print('3.3.2.4 trs', len(trs), 'tables', seg.count('<table'))
vals=[]
for tr in trs[1:]:
    tds=re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    vals.append(txt(tds[2]) if len(tds)==5 else txt(tds[1]))
print('values(14):', vals)
assert len(vals)==14
assert sorted(vals)==sorted(['过去36个月无需求','被替代,过去36个月无需求','库存深度超过12个月','被替代,库存深度超过12个月','正常','被替代,正常','过去36个月无需求','被替代,过去36个月无需求','过去12个月无需求','被替代,过去12个月无需求','库存深度超过12个月','被替代,库存深度超过12个月','正常','被替代,正常'])
# top-level structure
after=seg[seg.find('</table>')+8:]
print('after table starts with <h4:', after[:40])
print('before table:', txt(seg[:seg.find('<table')])[:200])

# 2) 3.4
i2=c.find('seq-marker="3.4"'); j2=c.find('seq-marker="3.5"')
s34=c[i2:j2]
links=s34.count('<a href=')
trs34=re.findall(r'<tr[^>]*>(.*?)</tr>', s34, re.S)
seqs=[]
for tr in trs34:
    tds=re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    if tds: seqs.append(txt(tds[0]))
print('3.4 rows', len(seqs), 'seq ok', seqs==[str(k) for k in range(1,57)], 'links', links)

# 3) 4.2 标签说明枚举
i42=c.find('seq-marker="4.2"'); j42=c.find('seq-marker="5"')
enum=re.search(r'全部 / 正常 / [^<]+', c[i42:j42])
print('4.2 enum:', enum.group(0)[:220] if enum else None)

# 4) 评论
r=cli(['drive','+list-comments','--token',DOC,'--type','wiki','--as','user'])
print('comments', r.get('data',{}).get('count'))
# 5) 残留
for kw in ['判断逻辑（三步）','边界说明','输出字段：','按库存标签（呆滞 / 过剩 / 正常）分组']:
    print('residual', kw, c.count(kw))
