# -*- coding: utf-8 -*-
import json, subprocess
BASE=r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN='AQxos6Hd9hQhYvtJfuscuorSnyc'
def cli(a):
    r=subprocess.run([NODE,RUNJS]+a,capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=BASE)
    try: return json.loads(r.stdout)
    except Exception: return {'ok':False,'raw':r.stdout[:500],'err':r.stderr[:300]}
d=cli(['sheets','+workbook-info','--spreadsheet-token',TOKEN,'--as','user'])
print(json.dumps(d,ensure_ascii=False)[:1500])
d=cli(['sheets','+cells-get','--spreadsheet-token',TOKEN,'--sheet-id','W1Qf4l','--range','A1:L9','--include','value','--max-chars','0','--as','user'])
r=d['data']['ranges'][0]
print('rows', r.get('row_indices'), 'start', r.get('start_row'), r.get('start_col') if 'start_col' in r else '')
for i,row in enumerate(r['cells']):
    print(i, [ (c.get('value') or '') for c in row])
