# -*- coding: utf-8 -*-
"""统一实例表天数口径为保留2位小数（与3.3.1一致），日期字段按 ROUNDDOWN 整天顺延。"""
import json, subprocess
BASE=r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN='AQxos6Hd9hQhYvtJfuscuorSnyc'
def cli(a, stdin=None):
 r=subprocess.run([NODE,RUNJS]+a,input=stdin,capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=BASE)
 try: return json.loads(r.stdout)
 except Exception: return {'ok':False,'raw':r.stdout[:400],'err':r.stderr[:300]}
def setcells(sid, rng, data):
 d=cli(['sheets','+cells-set','--spreadsheet-token',TOKEN,'--sheet-id',sid,'--range',rng,'--cells','-','--as','user'], stdin=json.dumps(data, ensure_ascii=False))
 print('set',sid,rng,d.get('ok'), '' if d.get('ok') else str(d)[:300])
 assert d.get('ok')

# 周度扣减辅助 剩余3个块：天数保留2位小数
blocks=[(46,42,36,45),(51,42,39,50),(72,68,62,71),(77,68,65,76),(98,94,88,97),(103,94,91,102)]
for r,cond,sumrow,tail in blocks:
    setcells('OZFxzG', 'B%d:C%d'%(r,r), [[
        {'formula':'=IF(B%d=0,9999,ROUND(SUM(B%d:M%d)+B%d,2))'%(cond,sumrow,sumrow,tail)},
        {'value':'保留2位小数'}]])
for rng in ['B20:C26','B46:C52','B72:C78','B98:C104']:
    v=cli(['sheets','+formula-verify','--spreadsheet-token',TOKEN,'--sheet-id','OZFxzG','--range',rng,'--as','user'])
    err=(v.get('data') or {}).get('total_errors')
    print('verify',rng,'errors',err)
    assert v.get('ok') and err==0

# 主实例表：日期 = 数据日期 + ROUNDDOWN(天数, 0)
payload=[]
for r in range(3,7):
    payload.append([
        {'formula':'=A%d+ROUNDDOWN(AB%d,0)'%(r,r)},
        {'formula':'=A%d+ROUNDDOWN(AD%d,0)'%(r,r)},
    ])
setcells('XSOyHe','AG3:AH6',payload)
v=cli(['sheets','+formula-verify','--spreadsheet-token',TOKEN,'--sheet-id','XSOyHe','--range','A1:BM6','--as','user'])
print('verify XSOyHe errors',(v.get('data') or {}).get('total_errors'))
assert v.get('ok') and (v.get('data') or {}).get('total_errors')==0
# 读取行3结果
d=cli(['sheets','+cells-get','--spreadsheet-token',TOKEN,'--sheet-id','XSOyHe','--range','AA3:AH3','--include','value,formula','--as','user'])
cells=d['data']['ranges'][0]['cells'][0]
for col,c in zip(['AA','AB','AC','AD','AE','AF','AG','AH'],cells):
    print(col, c.get('value'), str(c.get('formula',''))[:80])
