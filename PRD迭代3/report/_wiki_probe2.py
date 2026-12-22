import json, subprocess, io, re, html

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'

r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC,
                    '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
d = json.loads(r.stdout)['data']['document']
c = d['content']
io.open('_wiki_probe2.xml', 'w', encoding='utf-8').write(c)
print('REV', d.get('revision_id'), 'LEN', len(c))

rm = d.get('reference_map', {})
print('COMMENTS', list(rm.get('comments', {}).keys()))
for k, v in rm.get('comments', {}).items():
    m = re.search(r'block-id="([^"]+)"', v['data'])
    bid = m.group(1) if m else '?'
    print('  ', k, bid[:14], 'present', bid in c)

# 标题结构
print('\n=== HEADINGS ===')
for m in re.finditer(r'<(h[1-4]) id="([^"]+)"[^>]*>([^<]*)</\1>', c):
    print(m.group(1), m.group(3)[:40])

# 各段落 marker
print('\n=== MARKERS ===')
print(re.findall(r'seq-marker="([^"]+)"', c))
