import json
import re
import subprocess
import sys

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if not r.stdout.strip():
        raise RuntimeError('EMPTY STDOUT: ' + r.stderr[:500])
    return json.loads(r.stdout)


def fetch(path):
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    doc = d['data']['document']
    open(path, 'w', encoding='utf-8').write(doc['content'])
    return doc['revision_id'], doc['content']


def table34(content):
    i = content.find('seq-marker="3.4"')
    j = content.find('seq-marker="3.5"', i)
    assert i > 0 and j > i
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', content[i:j], re.S)
    out = []
    for r in rows:
        tds = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
        if not tds:
            continue
        cell = tds[0]
        m = re.search(r'<p id="([^"]+)">(.*?)</p>', cell, re.S)
        name = re.sub(r'<[^>]+>', '', tds[1]).strip() if len(tds) > 1 else ''
        out.append((m.group(1) if m else None,
                    re.sub(r'<[^>]+>', '', m.group(2)).strip() if m else '',
                    name))
    return i, j, out


rev, before = fetch('_xj16_v4_before.xml')
_, _, rows = table34(before)
print('BEFORE REV', rev, 'DATA ROWS', len(rows))
assert len(rows) == 59, len(rows)

changes = []
for idx, (pid, old, name) in enumerate(rows, 1):
    if old != str(idx):
        changes.append((pid, str(idx), name, old))
print('CHANGES', len(changes))
for pid, new, name, old in changes:
    print('  ', repr(old), '->', new, name)

for pid, new, name, old in changes:
    assert pid
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
             '--doc-format', 'xml', '--block-id', pid,
             '--content', '<p>%s</p>' % new, '--as', 'user'])
    assert d.get('ok') and (d.get('data') or {}).get('result') == 'success', (name, d)

rev2, after = fetch('_xj16_v4_final.xml')
ia, ja, ra = table34(before)
ib, jb, rb = table34(after)
seqs = [x[1] for x in rb]
print('AFTER REV', rev2, 'SEQS', seqs[:12], '...', seqs[-4:])
assert seqs == [str(x) for x in range(1, 60)], seqs
assert [x[2] for x in ra] == [x[2] for x in rb], '字段名变化'
assert before[:ia] == after[:ib] and before[ja:] == after[jb:], '3.4 之外有变化'
print('OUTSIDE_34_IDENTICAL True')
for kw in ['replaceDef', '替代时间', '替代链条展示']:
    print('KEEP', kw, after.count(kw))
print('H', len(re.findall(r'<h[1-6] ', after)),
      'IMG', len(re.findall(r'<img ', after)),
      'SHEET', len(re.findall(r'<sheet ', after)),
      'COMMENT', len(re.findall(r'comment-refs=', after)),
      'LINK', len(re.findall(r'<a href=', after)))
