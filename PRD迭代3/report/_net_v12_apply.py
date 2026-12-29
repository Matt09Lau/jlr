# -*- coding: utf-8 -*-
"""Se5pd V12：3.3.1.2 按 Xj16 3.3.1 结构重写为 5 条公式 + 内嵌实例表"""
import json, re, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'
TK = 'Wylcsw4jBhgOeYthbCucSxCpnLg'
SID = open(BASE + '/_net_v12_mad_sid.txt', encoding='utf-8').read().strip()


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
    assert d.get('ok'), d
    doc = d['data']['document']
    open(BASE + '/' + name, 'w', encoding='utf-8').write(doc['content'])
    print('FETCH rev', doc['revision_id'], '->', name)
    return doc['content']


def replace_by_text(xml, needle, content, tag):
    # 只在 3.3.1.2 区间找，避免误伤
    lo, hi = xml.find('3.3.1.2">'), xml.find('seq-marker="3.3.2"')
    seg = xml[lo:hi]
    idx = seg.find(needle)
    assert idx >= 0, ('needle not found', needle)
    start = seg.rfind('<li id="', 0, idx)
    assert start >= 0
    bid = re.match(r'<li id="([^"]+)"', seg[start:]).group(1)
    ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
            '--content', content, '--block-id', bid, '--as', 'user']), tag)
    return fetch('_net_v12_step.xml')


STEPS = [
    ('全网销量：按该配件',
     '<li seq="1" seq-marker="1. "><b>过去1年加权月均销量</b>：过去1年加权月均销量 ＝ 0.5 × 过去3个月月均销量 ＋ 0.3 × 过去6个月月均销量 ＋ 0.2 × 过去12个月月均销量；结果保留 2 位小数。各月均销量均按该配件在当前仓网下全部仓库的原始销量之和计算（仓网下全网销量，按配件号精确匹配，不按最新替代件号归并），即本报表.过去1年加权月均销量。</li>',
     '3.3.1.2 公式1 过去1年加权月均销量'),
    ('全网过去一年加权MAD',
     '<li seq="2" seq-marker="2. "><b>预期库存月数</b>：预期库存月数 ＝ IFERROR(本报表.全网预期库存数量 ÷ 本报表.过去1年加权月均销量, -1)，结果保留 2 位小数；过去1年加权月均销量 ＝ 0（或空）时记 -1。</li>',
     '3.3.1.2 公式2 预期库存月数'),
    ('单日使用量 ＝ 加权MAD',
     '<li seq="3" seq-marker="3. "><b>预期库存天数</b>：预期库存天数 ＝ 预期库存月数 × 30（按未取整的月数计算），结果保留 2 位小数；预期库存月数 ＝ -1 时记 -1。</li>',
     '3.3.1.2 公式3 预期库存天数'),
    ('预期库存月数 ＝ 本报表',
     '<li seq="4" seq-marker="4. "><b>可用月数</b>：可用月数 ＝ IFERROR(本报表.全网可用库存数量 ÷ 本报表.过去1年加权月均销量, -1)，结果保留 2 位小数；过去1年加权月均销量 ＝ 0（或空）时记 -1。</li>',
     '3.3.1.2 公式4 可用月数'),
    ('预期库存天数 ＝ 预期库存月数',
     '<li seq="5" seq-marker="5. "><b>可用天数</b>：可用天数 ＝ 可用月数 × 30（按未取整的月数计算），结果保留 2 位小数；可用月数 ＝ -1 时记 -1。</li>',
     '3.3.1.2 公式5 可用天数'),
]

xml = fetch('_net_v12_before.xml')
for needle, content, tag in STEPS:
    xml = replace_by_text(xml, needle, content, tag)

# 删除「计算公式：」引导段（Xj16 无此行）
m = re.search(r'<p id="([^"]+)">计算公式：</p>', xml[xml.find('3.3.1.2">'):xml.find('seq-marker="3.3.2"')])
assert m, '计算公式段落未找到'
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', m.group(1), '--as', 'user']), '删「计算公式：」引导段')
xml = fetch('_net_v12_step.xml')

# 文字实例段替换为内嵌 sheet 块（先插后删）
lo, hi = xml.find('3.3.1.2">'), xml.find('seq-marker="3.3.2"')
m = re.search(r'<p id="([^"]+)">计算实例：以旧配件', xml[lo:hi])
assert m, '文字实例段未找到'
bid = m.group(1)
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
        '--content', '<sheet sheet-id="%s" token="%s"/>' % (SID, TK),
        '--block-id', bid, '--as', 'user']), '插入加权MAD计算实例内嵌表')
xml = fetch('_net_v12_step.xml')
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', bid, '--as', 'user']), '删除原文字计算实例段')

final = fetch('_net_v12_final.xml')
assert 'sheet-id="%s"' % SID in final
assert '计算实例：以旧配件' not in final
print('VERIFY OK')
