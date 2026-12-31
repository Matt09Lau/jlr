# -*- coding: utf-8 -*-
import subprocess, json, copy, xml.etree.ElementTree as ET

BASE = r'D:/数策/捷豹路虎项目'
DOC = 'Nne8dluccoGoQ7xpEEGcgbXgn3e'
LARK = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd'

def run_cli(args, timeout=300):
    p = subprocess.run([LARK] + args, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    j = json.loads(p.stdout or '{}')
    if not j.get('ok'):
        raise RuntimeError(json.dumps(j, ensure_ascii=False)[:2000])
    return j

def fetch():
    j = run_cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml'])
    return j['data']['document']['content'], j['data']['document'].get('revision_id')

def resched_table(root):
    hits = [t for t in root.findall('table') if '需求确认排期' in ''.join(t.itertext())
            and 'P09' in ''.join(t.itertext()) and '新增BA' in ''.join(t.itertext())]
    assert len(hits) == 1, len(hits)
    return hits[0]

def owner_of(tbl, pid):
    for tr in tbl.findall('.//tbody/tr'):
        tds = tr.findall('td')
        if ''.join(tds[0].itertext()).strip() == pid:
            return ''.join(tds[5].itertext()).strip()
    raise KeyError(pid)

# double fetch consistency guard
xml0, rev0 = fetch()
xml0b, rev0b = fetch()
assert owner_of(resched_table(ET.fromstring('<root>' + xml0 + '</root>')), 'P06') == \
       owner_of(resched_table(ET.fromstring('<root>' + xml0b + '</root>')), 'P06'), 'transient snapshot'
print('before rev:', rev0, 'P04=', owner_of(resched_table(ET.fromstring('<root>' + xml0 + '</root>')), 'P04'),
      'P06=', owner_of(resched_table(ET.fromstring('<root>' + xml0 + '</root>')), 'P06'))
root = ET.fromstring('<root>' + xml0 + '</root>')
t0 = resched_table(root)
old_id = t0.attrib['id']

new_tbl = copy.deepcopy(t0)
new_tbl.attrib.pop('id', None)
changed = []
for tr in new_tbl.findall('.//tbody/tr'):
    tds = tr.findall('td')
    pid = ''.join(tds[0].itertext()).strip()
    if pid in ('P04', 'P06'):
        owner_td = tds[5]
        ps = owner_td.findall('p')
        filled = [p for p in ps if ''.join(p.itertext()).strip()]
        assert len(filled) == 1, (pid, [''.join(p.itertext()) for p in ps])
        old_owner = ''.join(filled[0].itertext()).strip()
        new_owner = '刘时超' if pid == 'P04' else '刘杨'
        assert old_owner != new_owner, (pid, old_owner)
        filled[0].text = new_owner
        changed.append((pid, old_owner, new_owner))
print('changed:', changed)
assert changed == [('P04', '刘杨', '刘时超'), ('P06', '刘时超', '刘杨')]

old_rows = t0.findall('.//tbody/tr')
new_rows = new_tbl.findall('.//tbody/tr')
assert len(old_rows) == len(new_rows) == 9
for a, b in zip(old_rows, new_rows):
    va = [''.join(x.itertext()).strip() for x in a.findall('td')]
    vb = [''.join(x.itertext()).strip() for x in b.findall('td')]
    pid = va[0]
    if pid in ('P04', 'P06'):
        assert va[:5] == vb[:5] and va[6:] == vb[6:] and va[5] != vb[5]
    else:
        assert va == vb, pid

new_xml = ET.tostring(new_tbl, encoding='unicode')
assert new_xml.startswith('<table>')
open(BASE + r'\PRD迭代3\_rc_sec3_reschedule_v4.xml', 'w', encoding='utf-8').write(new_xml)

# check if new table already inserted (idempotent on retry)
xml1, rev1 = fetch()
root1 = ET.fromstring('<root>' + xml1 + '</root>')
already = [t.attrib['id'] for t in root1.findall('table')
           if '需求确认排期' in ''.join(t.itertext()) and '新增BA' in ''.join(t.itertext())
           and owner_of(t, 'P04') == '刘时超' and owner_of(t, 'P06') == '刘杨']
if not already:
    run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
             '--block-id', old_id, '--doc-format', 'xml', '--content', '@./PRD迭代3/_rc_sec3_reschedule_v4.xml'])
    xml1, rev1 = fetch()
    root1 = ET.fromstring('<root>' + xml1 + '</root>')
    already = [t.attrib['id'] for t in root1.findall('table')
               if '需求确认排期' in ''.join(t.itertext()) and '新增BA' in ''.join(t.itertext())
               and owner_of(t, 'P04') == '刘时超' and owner_of(t, 'P06') == '刘杨']
hits1 = [t.attrib['id'] for t in root1.findall('table') if '需求确认排期' in ''.join(t.itertext()) and 'P09' in ''.join(t.itertext())]
print('after insert rev:', rev1, 'tables:', hits1, 'already:', already)
assert len(already) == 1 and old_id in hits1
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--start-block-id', old_id, '--end-block-id', old_id])
xml2, rev2 = fetch()
open(BASE + r'\PRD迭代3\_receipt_plan_v11_owner.xml', 'w', encoding='utf-8').write(xml2)
print('DONE final rev:', rev2)
