# -*- coding: utf-8 -*-
import json, subprocess, re, io
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC='Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
r=subprocess.run([NODE,RUNJS,'docs','+fetch','--doc',DOC,'--detail','with-ids','--doc-format','xml','--as','user'],capture_output=True,text=True,encoding='utf-8',errors='replace')
d=json.loads(r.stdout); doc=d['data']['document']; c=doc['content']
io.open('_m_after34.xml','w',encoding='utf-8').write(c)
print('REV',doc.get('revision_id'))
print('seq-marker 3.4 count', c.count('seq-marker="3.4"'), '3.5', c.count('seq-marker="3.5"'))
i=c.find('计算输出（56 个）')
print(repr(c[i-260:i+200]))
i=c.find('下表为报表最终字段实例')
print(repr(c[i-160:i+120]))
