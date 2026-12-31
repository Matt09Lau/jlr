import json, subprocess, io, re, html, xml.etree.ElementTree as ET
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'

r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
                    '--doc-format', 'xml', '--as', 'user'], capture_output=True,
                   text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)['data']['document']
c = d['content']
io.open('_review1222_before.xml', 'w', encoding='utf-8').write(c)
print('REV', d.get('revision_id'), 'LEN', len(c))
rm = d.get('reference_map', {})
comments = rm.get('comments', {})
print('COMMENTS', len(comments), list(comments.keys()))
for k, v in comments.items():
    b = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = b.group(1) if b else '?'
    txt = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', v.get('data', ''))))[:110]
    print(' ', k, bid[:14], 'present', bid in c, '|', txt)
print('MARKERS', re.findall(r'seq-marker="([^"]+)"', c))
imgs = [(m.group(1), m.group(0)[:180]) for m in re.finditer(r'<img id="([^"]+)"([^>]*)/?>', c)]
print('IMAGES', len(imgs))
for iid, raw in imgs[:30]:
    pre = c[:c.find('id="' + iid + '"')]
    markers = re.findall(r'seq-marker="([^"]+)"', pre)
    print(' ', iid[:14], 'marker', markers[-1] if markers else '?', raw[:150])

def section(a, b=None):
    i = c.find('seq-marker="' + a + '"')
    j = c.find('seq-marker="' + b + '"', i + 1) if b else len(c)
    return c[max(0, i - 80):j]

for sec, nxt in [('3.3.1', '3.3.2'), ('3.3.2.1', '3.3.2.2'), ('3.3.2.2', '3.3.2.3'),
                 ('3.3.2.4', '3.3.3'), ('3.3.4', '3.4')]:
    s = section(sec, nxt)
    io.open('_review1222_' + sec + '.xml', 'w', encoding='utf-8').write(s)
    t = html.unescape(re.sub('<[^>]+>', ' ', s))
    t = re.sub(r'\s+', ' ', t)
    print('\n===== ' + sec + ' (len=' + str(len(s)) + ') =====')
    print(t[:4500])
