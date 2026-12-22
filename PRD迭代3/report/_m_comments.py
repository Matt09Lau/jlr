# -*- coding: utf-8 -*-
import json, subprocess
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC='Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
r=subprocess.run([NODE,RUNJS,'drive','+list-comments','--token',DOC,'--type','wiki','--as','user'],capture_output=True,text=True,encoding='utf-8',errors='replace')
try:
    d=json.loads(r.stdout)
    dd=d.get('data',{})
    print('count', dd.get('count'), 'items', len(dd.get('items',[])))
    for it in dd.get('items',[]):
        print(' ', it.get('comment_id'), '|', (it.get('reply_list',{}).get('replies') or [{}])[0].get('content',{}).get('elements',[{}])[0].get('text_run',{}).get('text','')[:60] if it.get('reply_list') else '', '| solved', it.get('is_solved'))
except Exception as e:
    print('ERR', r.stdout[:400], r.stderr[:300])
