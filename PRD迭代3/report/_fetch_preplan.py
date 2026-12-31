# -*- coding: utf-8 -*-
import json, subprocess, sys, re, html
BASE=r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC='LLMadLKAIodFwtxcUhBc3iw3nnc'
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
def cli(a):
    r=subprocess.run([NODE,RUNJS]+a,capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=BASE)
    try: return json.loads(r.stdout)
    except Exception: return {'ok':False,'raw':r.stdout[:600],'err':r.stderr[:300]}
d=cli(['docs','+fetch','--doc',DOC,'--detail','with-ids','--doc-format','xml','--as','user'])
if not d.get('ok'):
    print('FAIL',str(d)[:600]); sys.exit(1)
doc=d['data']['document']
c=doc['content']
open('_preplan.xml','w',encoding='utf-8').write(c)
print('REV',doc.get('revision_id'),'LEN',len(c),'TITLE',doc.get('title'))
print('=== HEADINGS ===')
for m in re.finditer(r'<h([1-4]) id="([^"]+)"[^>]*?(?:seq-marker="([^"]*)")?[^>]*>(.*?)</h\1>',c,re.S):
    print('h%s'%m.group(1), m.group(3) or '-', '|', html.unescape(re.sub('<[^>]+>','',m.group(4))), '|', m.group(2))
