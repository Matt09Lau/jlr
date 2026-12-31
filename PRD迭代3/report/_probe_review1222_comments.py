import json, subprocess, io, re, html
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c',
                    '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)['data']['document']
c = d['content']
io.open('_review1222_before.xml', 'w', encoding='utf-8').write(c)
rm = d.get('reference_map', {})
for k, v in sorted(rm.get('comments', {}).items(), key=lambda x: int(x[0][1:])):
    m = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = m.group(1) if m else '?'
    pos = c.find('id="' + bid + '"')
    pre = re.findall(r'seq-marker="([^"]+)"', c[:pos])
    sec = pre[-1] if pre else '?'
    txt = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', v.get('data', ''))))[:160]
    raw = c[max(0, pos - 120):pos + 320].replace('\n', ' ')
    print('\n==', k, 'sec', sec, 'bid', bid)
    print('  comment:', txt)
    print('  raw:', raw[:420])
