# -*- coding: utf-8 -*-
"""替换 PRD 4.1 展示配图为 v4（替代链条展示同替代链页面胶囊样式）"""
import json, re, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'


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
m1 = re.search(r'<img id="([^"]+)" name="net_stock_alert_20261229_v3\.png"', xml)
m2 = re.search(r'<img id="([^"]+)" name="net_stock_alert_trend_20261229_v3\.png"', xml)
assert m1 and m2
OLD1, OLD2 = m1.group(1), m2.group(1)

imgs = ('<img path="@./net_stock_alert_20261229_v4.png" width="760" caption="全网级库存短缺与过量预警展示页（CJLR / JLR / JLRC 三仓网 tab，替代链条展示同替代链页面胶囊链样式）"/>'
        '<img path="@./net_stock_alert_trend_20261229_v4.png" width="760" caption="查看趋势图弹窗（过去10年需求折线图）"/>')
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
        '--content', imgs, '--block-id', OLD2, '--as', 'user']), '4.1 插入 v4 截图')
for bid, tag in [(OLD1, '删除旧 v3 列表图'), (OLD2, '删除旧 v3 趋势图')]:
    ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
            '--block-id', bid, '--as', 'user']), '4.1 ' + tag)

c = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
xml = c['data']['document']['content']
open(BASE + '/_net_v13_imgs_check.xml', 'w', encoding='utf-8').write(xml)
print('REV', c['data']['document']['revision_id'])
print('IMGS', re.findall(r'<img[^>]+name="([^"]+)"', xml))
assert 'net_stock_alert_20261229_v4.png' in xml and 'net_stock_alert_trend_20261229_v4.png' in xml
assert 'net_stock_alert_20261229_v3.png' not in xml and 'net_stock_alert_trend_20261229_v3.png' not in xml
print('VERIFY OK')
