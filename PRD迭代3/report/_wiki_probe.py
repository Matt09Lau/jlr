# -*- coding: utf-8 -*-
import json, subprocess, io, re, html
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:800], 'err': r.stderr[:400]}


d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
if not d.get('ok'):
    print('FETCH_FAIL', json.dumps(d, ensure_ascii=False)[:1500])
    raise SystemExit(1)
doc = d['data']['document']
c = doc['content']
io.open('_wiki_3210_before.xml', 'w', encoding='utf-8').write(c)
print('REV', doc.get('revision_id'), 'LEN', len(c))
print('--- HEADINGS ---')
for m in re.finditer(r'<(h[1-5]) id="([^"]+)"([^>]*)>(.*?)</\1>', c, re.S):
    marker = re.search(r'seq-marker="([^"]+)"', m.group(3))
    txt = re.sub('<[^>]+>', '', m.group(4))
    print(m.group(1), (marker.group(1) if marker else '').ljust(10), txt.strip()[:60], m.group(2)[:12])
print('--- COMMENT REFS COUNT ---', c.count('comment-refs'))
for m in re.finditer(r'comment-refs="([^"]+)"', c):
    ln = c.count('\n', 0, m.start()) + 1
    print('  COMMENT', m.group(1)[:40], 'at char', m.start())
