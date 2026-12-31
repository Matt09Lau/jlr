# -*- coding: utf-8 -*-
import subprocess, json, copy, xml.etree.ElementTree as ET
BASE = r'D:/数策/捷豹路虎项目'; DOC='Nne8dluccoGoQ7xpEEGcgbXgn3e'
LARK = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd'
def run_cli(args):
    p = subprocess.run([LARK]+args, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8')
    j = json.loads(p.stdout or '{}')
    if not j.get('ok'): raise RuntimeError(json.dumps(j, ensure_ascii=False)[:1200])
    return j
def fetch():
    j = run_cli(['docs','+fetch','--doc',DOC,'--detail','with-ids','--scope','full','--doc-format','xml'])
    return j['data']['document']['content'], j['data']['document'].get('revision_id')
xml0, rev0 = fetch()
root = ET.fromstring('<root>'+xml0+'</root>')
t = [x for x in root.findall('table') if '原始文件' in ''.join(x.itertext()) and '合并组数' in ''.join(x.itertext())]
assert len(t)==1
t0=t[0]; old_id=t0.attrib['id']
tr = t0.findall('.//tbody/tr')[0]
last_td = tr.findall('td')[-1]
assert ''.join(last_td.itertext()).strip()=='5', ''.join(last_td.itertext())
last_td.findall('p')[0].text='4'
new_xml = ET.tostring(t0, encoding='unicode').replace(f' id="{old_id}"','',1)
open(BASE+r'\PRD迭代3\_rc_audit_count_fix.xml','w',encoding='utf-8').write(new_xml)
run_cli(['docs','+update','--doc',DOC,'--command','block_insert_after','--block-id',old_id,'--doc-format','xml','--content','@./PRD迭代3/_rc_audit_count_fix.xml'])
xml1, rev1 = fetch()
assert old_id in xml1
run_cli(['docs','+update','--doc',DOC,'--command','block_delete','--start-block-id',old_id,'--end-block-id',old_id])
xml2, rev2 = fetch()
open(BASE+r'\PRD迭代3\_receipt_plan_v13_audit.xml','w',encoding='utf-8').write(xml2)
print('DONE rev:', rev0, '->', rev2)
