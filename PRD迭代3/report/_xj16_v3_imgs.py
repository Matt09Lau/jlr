# -*- coding: utf-8 -*-
"""替换 Xj16 PRD 4.1 分仓展示配图为 v2（新增 3 字段与胶囊链）"""
import json, re, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def ck(d, tag):
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + tag + ('' if ok else ' | ' + str(d.get('error') or d)[:250]))
    assert ok, (tag, d)


d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
xml = d['data']['document']['content']
m = re.search(r'<img id="([^"]+)" name="stock_alert_fc_prefix_20261224\.png"', xml)
assert m, '旧配图未找到'
OLD = m.group(1)
NEW = ('<img path="@./stock_alert_fc_prefix_20261230_v2.png" width="760" '
       'caption="分仓级库存短缺与过量预警展示页（含替代时间、替代是否超过一年、替代链条展示胶囊链）"/>')
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
        '--content', NEW, '--block-id', OLD, '--as', 'user']), '4.1 插入 v2 截图')
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', OLD, '--as', 'user']), '4.1 删除旧截图')

c = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
xml = c['data']['document']['content']
open(BASE + '/_xj16_v3_final.xml', 'w', encoding='utf-8').write(xml)
print('REV', c['data']['document']['revision_id'])
print('IMGS', re.findall(r'<img[^>]+name="([^"]+)"', xml))
assert 'stock_alert_fc_prefix_20261230_v2.png' in xml
assert 'stock_alert_fc_prefix_20261224.png' not in xml
print('VERIFY OK')
