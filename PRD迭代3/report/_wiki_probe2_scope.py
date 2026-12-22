import io, re, html

c = io.open('_wiki_probe2.xml', encoding='utf-8').read()
t = html.unescape(re.sub('<[^>]+>', ' ', c))
print('=== 文档里 65 / 67 出现处 ===')
for m in re.finditer(r'6[57]\s*个', t):
    print(' ', t[max(0,m.start()-60):m.end()+30].replace('\n',' '))

# 实例表末尾列
import json, subprocess
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
r = subprocess.run([NODE, RUNJS, 'sheets', '+cells-get', '--spreadsheet',
                    'AQxos6Hd9hQhYvtJfuscuorSnyc', '--sheet-id', 'XSOyHe',
                    '--range', 'A1:CN2', '--include', 'value', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    d = json.loads(r.stdout)
    vals = d['data'].get('values') or []
    print('\n=== 实例表 XSOyHe 表头(非空单元格) ===')
    hdr = vals[0] if vals else []
    def colname(i):
        s=''
        i+=1
        while i:
            i,r0=divmod(i-1,26); s=chr(65+r0)+s
        return s
    filled=[(colname(i),v) for i,v in enumerate(hdr) if v not in (None,'')]
    print('count',len(filled),'last',filled[-5:])
except Exception as e:
    print('sheets err',str(e)[:300], r.stdout[:300])
