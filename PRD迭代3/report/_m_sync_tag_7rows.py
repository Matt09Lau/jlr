# -*- coding: utf-8 -*-
"""3.5 计算实例 XSOyHe：标签说明列（AP）公式改为 7 行标签口径的取值集合。"""
import json, subprocess
NODE=r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS=r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN='AQxos6Hd9hQhYvtJfuscuorSnyc'
SHEET='XSOyHe'
def cli(a, stdin=None):
    r=subprocess.run([NODE,RUNJS]+a, input=stdin, capture_output=True, text=True, encoding='utf-8', errors='replace')
    try: return json.loads(r.stdout)
    except Exception: return {'ok':False,'raw':r.stdout[:400],'err':r.stderr[:200]}

# 当前 AP 公式检查
d=cli(['sheets','+cells-get','--spreadsheet-token',TOKEN,'--sheet-id',SHEET,'--range','AP1:AP7','--include','formula,value','--max-chars','0','--as','user'])
for i,row in enumerate(d['data']['ranges'][0]['cells']):
    c=row[0]; print('R%d'%(i+1), 'value=',repr(c.get('value'))[:60], 'formula=',repr(c.get('formula'))[:160])

cells=[]
for r in range(3,8):
    f=('=IF(AB{r}=0,IF(AND(F{r}<>"",F{r}<>D{r}),"被替代,","")&"过去36个月无需求",'
       'IF(AND(AO{r}="正常",AA{r}>0,U{r}<=12,OR(F{r}="",F{r}=D{r})),"正常",'
       'IF(AND(F{r}<>"",F{r}<>D{r}),"被替代,","")&"过去36个月有需求"))').format(r=r)
    cells.append([{'formula': f}])
d=cli(['sheets','+cells-set','--spreadsheet-token',TOKEN,'--sheet-id',SHEET,'--range','AP3:AP7','--cells','-','--as','user'],
      stdin=json.dumps(cells,ensure_ascii=False))
print('write ok', d.get('ok'), str(d)[:200])

d=cli(['sheets','+formula-verify','--spreadsheet-token',TOKEN,'--sheet-id',SHEET,'--range','A1:BD7','--as','user'])
print('verify', d.get('ok'), d.get('data',{}).get('status'), 'errors=', d.get('data',{}).get('total_errors'))

d=cli(['sheets','+cells-get','--spreadsheet-token',TOKEN,'--sheet-id',SHEET,'--range','AO3:AP7','--include','value','--max-chars','0','--as','user'])
for row in d['data']['ranges'][0]['cells']:
    print([c.get('value') for c in row])
