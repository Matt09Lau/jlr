import json, subprocess, io, re, html

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
r = subprocess.run([NODE, RUNJS, 'docs', '+fetch', '--doc', DOC,
                    '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
doc = json.loads(r.stdout)['data']['document']
c = doc['content']
io.open('_wiki_combo_final.xml', 'w', encoding='utf-8').write(c)
print('REV', doc.get('revision_id'))
print('COMMENTS', list(doc.get('reference_map', {}).get('comments', {}).keys()))

def sec(a, b=None):
    i = c.find('seq-marker="' + a + '"')
    j = c.find('seq-marker="' + b + '"') if b else len(c)
    return html.unescape(re.sub('<[^>]+>', ' ', c[i:j]))

t32 = sec('3.2', '3.3')
t324 = sec('3.3.2.4', '3.3.3')
print('\n=== 3.2 ===\n', re.sub(r'\s+', ' ', t32)[:500])
print('\n=== 3.3.2.4 ===\n', re.sub(r'\s+', ' ', t324)[:1500])

print('\n=== 旧口径残留检查 ===')
for kw in ['最终仅输出一个标签', '取优先级最高的一项', '自上而下命中即停']:
    print('  ', kw, 'present=', kw in c, '| 3.3.2.4=', kw in t324)

print('\n=== 组合标签值(截图3个) ===')
for kw in ['被替代,过去36个月无需求', '被替代,过去36个月有需求', '过去36个月无需求']:
    print('  ', kw, kw in t324)

print('\n=== 2个字段位置 ===')
for marker in ['3.4', '4.2']:
    s = sec(marker, '3.5' if marker == '3.4' else None)
    print('  ', marker, '36个月内新件=', '36个月内新件' in s, '一次性买断=', '一次性买断' in s)
print('DONE')
