# -*- coding: utf-8 -*-
import json, subprocess, io
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC='Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
r=subprocess.run([NODE,RUNJS,'docs','+fetch','--doc',DOC,'--detail','with-ids','--doc-format','xml','--as','user'],capture_output=True,text=True,encoding='utf-8',errors='replace')
d=json.loads(r.stdout); doc=d['data']['document']; c=doc['content']
io.open('_m_now2.xml','w',encoding='utf-8').write(c)
print('REV', doc.get('revision_id'))
print('comments', list(doc.get('reference_map',{}).get('comments',{}).keys()))
i=c.find('seq-marker="3.3.2.4"'); j=c.find('seq-marker="3.3.2.5"')
print('3.3.2.4 len', j-i)
print(c[i-40:i+400])
