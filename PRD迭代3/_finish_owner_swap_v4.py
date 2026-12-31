# -*- coding: utf-8 -*-
import subprocess, json, xml.etree.ElementTree as ET
BASE = r'D:/数策/捷豹路虎项目'
DOC = 'Nne8dluccoGoQ7xpEEGcgbXgn3e'
LARK = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd'
def run_cli(args):
    p = subprocess.run([LARK] + args, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8')
    j = json.loads(p.stdout or '{}')
    if not j.get('ok'): raise RuntimeError(json.dumps(j, ensure_ascii=False)[:1500])
    return j
def fetch():
    j = run_cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml'])
    return j['data']['document']['content'], j['data']['document'].get('revision_id')
OLD = 'doxcnRbtHN4E4I52aF6bcUcKdUf'
NEW = 'doxcnrWJf0dnckZfmw2mHK1WTAb'
xml0, rev0 = fetch()
root0 = ET.fromstring('<root>' + xml0 + '</root>')
by_id = {t.attrib.get('id'): t for t in root0.findall('table')}
assert OLD in by_id and NEW in by_id, (OLD in by_id, NEW in by_id)
def owners(t):
    return {''.join(tr.findall('td')[0].itertext()).strip(): ''.join(tr.findall('td')[5].itertext()).strip()
            for tr in t.findall('.//tbody/tr')}
print('before rev:', rev0, 'NEW owners:', owners(by_id[NEW]))
assert owners(by_id[NEW])['P04'] == '刘时超' and owners(by_id[NEW])['P06'] == '刘杨'
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--start-block-id', OLD, '--end-block-id', OLD])
xml1, rev1 = fetch()
open(BASE + r'\PRD迭代3\_receipt_plan_v11_owner.xml', 'w', encoding='utf-8').write(xml1)
root1 = ET.fromstring('<root>' + xml1 + '</root>')
assert OLD not in xml1 and NEW in xml1
print('DONE final rev:', rev1)
print('tables:', [t.attrib.get('id') for t in root1.findall('table')])
print('final owners:', owners([t for t in root1.findall('table') if t.attrib.get('id') == NEW][0]))
