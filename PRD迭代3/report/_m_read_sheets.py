# -*- coding: utf-8 -*-
import json, subprocess, sys
BASE=r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN='AQxos6Hd9hQhYvtJfuscuorSnyc'
def cli(a):
    r=subprocess.run([NODE,RUNJS]+a,capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=BASE)
    try: return json.loads(r.stdout)
    except Exception: return {'ok':False,'raw':r.stdout[:500],'err':r.stderr[:300]}

for sheet,rng in [('W1Qf4l','A1:M10'),('XSOyHe','A1:BL6')]:
    d=cli(['sheets','+cells-get','--spreadsheet-token',TOKEN,'--sheet-id',sheet,'--range',rng,'--include','value,formula','--max-chars','0','--as','user'])
    print('=====',sheet, d.get('ok'))
    if not d.get('ok'):
        print(json.dumps(d,ensure_ascii=False)[:500]); continue
    r=d['data']['ranges'][0]
    for i,row in enumerate(r['cells']):
        vals=[]
        for c in row:
            v=c.get('value'); f=c.get('formula')
            vals.append((str(v) if v is not None else '') + ('{='+f+'}' if f else ''))
        print('R%d (%d):'%(r['row_indices'][i]+1 if 'row_indices' in r else i+1, len(row)), ' | '.join(vals))
