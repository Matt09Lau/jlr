# -*- coding: utf-8 -*-
import io,re,json
c=io.open('_m_after34.xml',encoding='utf-8').read()
# refresh from doc first
import subprocess
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC='Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
r=subprocess.run([NODE,RUNJS,'docs','+fetch','--doc',DOC,'--detail','with-ids','--doc-format','xml','--as','user'],capture_output=True,text=True,encoding='utf-8',errors='replace')
doc=json.loads(r.stdout)['data']['document']; c=doc['content']
io.open('_m_after34.xml','w',encoding='utf-8').write(c)
i=c.find('seq-marker="3.4"'); j=c.find('seq-marker="3.5"')
seg=c[i:j]
m=re.search(r'<table id="([^"]+)".*?</table>', seg, re.S)
frag=m.group(0)
print('table', m.group(1), 'len', len(frag), 'links', frag.count('<a href='))
trs=re.findall(r'<tr[^>]*>(.*?)</tr>', frag, re.S)
def txt(x): return re.sub(r'<[^>]+>','',x).strip()
rows=[]
for tr in trs:
    tds=re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    if tds: rows.append([txt(t) for t in tds])
print('rows', len(rows))
seqs=[r[0] for r in rows]
assert seqs==[str(k) for k in range(1,57)], seqs[:10]
print('seq ok 1..56')
for k in [10,16,17,18,19,20,27,28,29]:
    print(k, rows[k-1])
print('59 in doc', c.count('59'), '65 in doc', c.count('65'))
print('comments', list(doc.get('reference_map',{}).get('comments',{}).keys()))
# check 3.4 heading text
print(re.search(r'<h2[^>]*seq-marker="3.5">[^<]*</h2>', c).group(0)[:120])
