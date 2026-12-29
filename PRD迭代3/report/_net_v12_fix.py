# -*- coding: utf-8 -*-
"""Se5pd V12 修正：还原 3.3.1.2 第3条(预期库存天数)、删除残留旧第5条、清重复子表"""
import json, re, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'
TK = 'Wylcsw4jBhgOeYthbCucSxCpnLg'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def ck(d, tag):
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + tag + ('' if ok else ' | ' + str(d.get('error') or d.get('data'))[:300]))
    assert ok, (tag, d)


def fetch(name):
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    doc = d['data']['document']
    open(BASE + '/' + name, 'w', encoding='utf-8').write(doc['content'])
    print('FETCH rev', doc['revision_id'])
    return doc['content']


STEP3 = ('<li seq="3" seq-marker="3. "><b>预期库存天数</b>：预期库存天数 ＝ 预期库存月数 × 30'
         '（按未取整的月数计算），结果保留 2 位小数；预期库存月数 ＝ -1 时记 -1。</li>')

xml = fetch('_net_v12_fix_before.xml')
lo, hi = xml.find('3.3.1.2">'), xml.find('seq-marker="3.3.2"')
seg = xml[lo:hi]
# 定位被误覆盖的第3位 li（内容为「可用天数」且 seq="5"）
m = re.search(r'<li id="([^"]+)" seq="5" seq-marker="5\. "><b>可用天数</b>', seg)
assert m, '误覆盖 li 未找到'
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
        '--content', STEP3, '--block-id', m.group(1), '--as', 'user']), '还原第3条 预期库存天数')
xml = fetch('_net_v12_fix_mid.xml')
lo, hi = xml.find('3.3.1.2">'), xml.find('seq-marker="3.3.2"')
seg = xml[lo:hi]
m = re.search(r'<li id="([^"]+)"[^>]*>预期库存天数 ＝ 预期库存月数 × 30；可用天数', seg)
assert m, '残留旧第5条未找到'
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', m.group(1), '--as', 'user']), '删除残留旧第5条')
final = fetch('_net_v12_final.xml')
lo, hi = final.find('3.3.1.2">'), final.find('seq-marker="3.3.2"')
print('--- 3.3.1.2 FINAL ---')
print(final[lo:hi])

# 清理重复子表：PRD 引用 vZ9cLr，删除此前创建的 7xZyK7
v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TK, '--sheet-id', 'vZ9cLr'])
print('FORMULA-VERIFY vZ9cLr', json.dumps(v.get('data') or v, ensure_ascii=False)[:300])
d = cli(['sheets', '+sheet-delete', '--spreadsheet-token', TK, '--sheet-id', '7xZyK7', '--yes'])
print('DEL-DUP 7xZyK7', d.get('ok'), str(d)[:200])
