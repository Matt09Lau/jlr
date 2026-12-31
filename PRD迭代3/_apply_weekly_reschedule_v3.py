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
children = list(root)
h3_i = next(i for i, c in enumerate(children) if c.tag == 'h3' and '加资源后重排计划' in ''.join(c.itertext()))
h3_next = next(i for i in range(h3_i+1, len(children)) if children[i].tag == 'h3')
old_start = children[h3_i+1].attrib['id']
old_end = children[h3_next-1].attrib['id']
print('old range:', h3_i+1, '..', h3_next-1, old_start, old_end,
      [c.tag for c in children[h3_i+1:h3_next]])

# insert new content right after h3 (before old blocks)
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--block-id', children[h3_i].attrib['id'], '--doc-format', 'xml',
         '--content', '@./PRD迭代3/_rc_sec3_reschedule_v3.xml'])
xml1, rev1 = fetch()
print('after insert rev:', rev1)
root1 = ET.fromstring('<root>' + xml1 + '</root>')
c1 = list(root1)
h3_i1 = next(i for i, c in enumerate(c1) if c.tag == 'h3' and '加资源后重排计划' in ''.join(c.itertext()))
h3_next1 = next(i for i in range(h3_i1+1, len(c1)) if c1[i].tag == 'h3')
print('blocks after h3:', h3_next1 - h3_i1 - 1, 'first:', ''.join(c1[h3_i1+1].itertext())[:60])
assert old_start in xml1 and old_end in xml1
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--start-block-id', old_start, '--end-block-id', old_end])
xml2, rev2 = fetch()
open(BASE + r'\PRD迭代3\_receipt_plan_v10_weekly.xml', 'w', encoding='utf-8').write(xml2)
print('DONE final rev:', rev2)
