# -*- coding: utf-8 -*-
import subprocess, json, xml.etree.ElementTree as ET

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

xml0, rev0 = fetch()
print('before rev:', rev0)
root = ET.fromstring('<root>' + xml0 + '</root>')
h3 = [c for c in root if c.tag == 'h3' and '加资源后重排计划' in ''.join(c.itertext())]
assert len(h3) == 1
h3id = h3[0].attrib['id']
idx = list(root).index(h3[0])
placeholder = root[idx + 1]
assert placeholder.tag == 'p' and not ''.join(placeholder.itertext()).strip(), ET.tostring(placeholder, encoding='unicode')
pid = placeholder.attrib['id']
print('h3:', h3id, 'placeholder:', pid)

run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--block-id', pid, '--doc-format', 'xml', '--content', '@./PRD迭代3/_rc_sec3_reschedule.xml'])
xml1, rev1 = fetch()
print('after insert rev:', rev1)
assert pid in xml1
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--start-block-id', pid, '--end-block-id', pid])
xml2, rev2 = fetch()
open(BASE + r'\PRD迭代3\_receipt_plan_v8_weekly.xml', 'w', encoding='utf-8').write(xml2)
print('DONE final rev:', rev2)
