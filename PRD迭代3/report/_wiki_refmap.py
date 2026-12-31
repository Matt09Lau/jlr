# -*- coding: utf-8 -*-
import json, subprocess, io
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'

r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC,
                    '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=BASE)
d = json.loads(r.stdout)
doc = d['data']['document']
print('DOC KEYS', list(doc.keys()))
rm = doc.get('reference_map')
print('REFERENCE_MAP TYPE', type(rm), 'KEYS', list(rm.keys()) if isinstance(rm, dict) else None)
if rm is not None:
    io.open('_wiki_refmap.json', 'w', encoding='utf-8').write(
        json.dumps(rm, ensure_ascii=False, indent=2))
    print('DUMPED _wiki_refmap.json len', len(json.dumps(rm, ensure_ascii=False)))
    for k in (rm.keys() if isinstance(rm, dict) else []):
        print('KEY', k, '->', json.dumps(rm[k], ensure_ascii=False)[:400])
