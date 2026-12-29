# -*- coding: utf-8 -*-
"""Xj16 分仓版 3.3.2.4 标签说明按总仓 Se5pd 新标签口径调整（保留分仓前缀与分仓字段口径）"""
import json, re, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
DICT = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=5XYzoH'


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


def E(x):
    return x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def p(txt, attr='vertical-align="middle"'):
    return '<p %s>%s</p>' % (attr, txt)


def rel_link():
    return '<a href="%s"><span text-color="rgb(100,37,208)">替换关系</span></a>' % DICT


def cell(html, rowspan=None, attr='vertical-align="middle"'):
    rs = ' rowspan="%d"' % rowspan if rowspan else ''
    return '<td%s %s>%s</td>' % (rs, attr, html)


def row(seq, tag, desc, logic, tag_rs=None, seq_attr='vertical-align="middle"'):
    out = ''
    if seq is not None:
        out += cell(p(E(seq), 'align="center"'), attr=seq_attr)
    else:
        out += cell(p('', 'align="top"'), attr='vertical-align="top"')
    if tag is not None:
        out += cell(p(E(tag)), rowspan=tag_rs)
    if desc is not None:
        out += cell(p(E(desc)))
    else:
        out += cell(p('', 'align="top"'), attr='vertical-align="top"')
    out += cell(logic if isinstance(logic, str) else ''.join(p(E(x), 'align="top"') for x in logic), attr='vertical-align="top"')
    return '<tr>' + out + '</tr>'


# 替代是否超过一年口径（分仓版 3.4 无独立字段，在逻辑中给出完整定义）
OVER1 = ('；替代是否超过一年 ＝ 当前时间 − 替代时间（' + rel_link() +
         '.生效日期，即 Supersession.Valid From）＞ 365天 → 是，否则 → 否')
BE_REPL = ('；被替代 ＝ ' + rel_link() + '.最新替代件号 非空 且 ≠ 配件号')

ROWS = [
    row('1', '分仓呆滞', '被替代，替代超过1年',
        '库存标签 = 分仓呆滞 且 被替代 且 替代是否超过一年 = 是' + BE_REPL + OVER1, tag_rs=3),
    row(None, None, '被替代，替代未超过1年',
        '库存标签 = 分仓呆滞 且 被替代 且 替代是否超过一年 = 否'),
    row('2', None, '未被替代',
        '库存标签 = 分仓呆滞 且 未被替代（最新替代件号为空或 ＝ 配件号）', seq_attr='vertical-align="middle"'),
    row('3', '分仓过剩', '被替代,替代超过1年',
        '库存标签 = 分仓过剩 且 过去36个月需求 ＞ 0 且 被替代 且 替代是否超过一年 = 是', tag_rs=5),
    row(None, None, '被替代，替代未超过1年',
        '库存标签 = 分仓过剩 且 过去36个月需求 ＞ 0 且 被替代 且 替代是否超过一年 = 否'),
    row('4', None, '需求下降',
        ['库存标签 = 分仓过剩 且 近12个月需求较前12个月需求下降 ≥ 50%；',
         '（近第 13~24 个月需求 − 近12个月需求）÷ 近第 13~24 个月需求 ≥ 50%；近第 13~24 个月需求 ＝ 0 时不命中（销量口径同「过去3个月月均销量」）']),
    row('5', None, '最小采购量限制',
        '库存标签 = 分仓过剩 且 MOQ ＞ 可用库存数量'),
    row('6', None, '未被替代',
        '库存标签 = 分仓过剩 且 过去36个月需求 ＞ 0 且 未被替代（最新替代件号为空或 ＝ 配件号）'),
    row('7', '正常', '正常', '库存标签 = 正常', seq_attr='vertical-align="middle"'),
]

NEW_TABLE = (
    '<table><colgroup><col width="50"/><col width="96"/><col width="210"/><col width="480"/></colgroup>'
    '<thead><tr>'
    '<th vertical-align="top">' + p('<b>序号</b>') + '</th>'
    '<th vertical-align="top">' + p('<b>库存标签</b>') + '</th>'
    '<th vertical-align="top">' + p('<b>标签说明（字段取值）</b>') + '</th>'
    '<th vertical-align="top">' + p('<b>判断逻辑</b>') + '</th>'
    '</tr></thead><tbody>' + ''.join(ROWS) + '</tbody></table>'
)

xml = fetch('_xj16_v2_before.xml')
lo, hi = xml.find('3.3.2.4">'), xml.find('3.3.3"')
assert lo > 0 and hi > lo
seg = xml[lo:hi]
m = re.search(r'<table id="([^"]+)">', seg)
assert m, '旧标签表未找到'
OLD_BID = m.group(1)
INTRO = re.search(r'<p id="([^"]+)">每个库存标签内的标签说明', seg).group(1)
print('OLD_TABLE', OLD_BID, 'INTRO', INTRO)

# 先插新表（带 PAD 组合避免 1011）
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
        '--content', '<p>PAD_XJ16</p>' + NEW_TABLE, '--block-id', OLD_BID, '--as', 'user']), '插入新标签表')
xml = fetch('_xj16_v2_step1.xml')

# 定位 PAD 与新表，删除 PAD 与旧表
lo, hi = xml.find('3.3.2.4">'), xml.find('3.3.3"')
seg = xml[lo:hi]
m_pad = re.search(r'<p id="([^"]+)">PAD_XJ16</p>', seg)
assert m_pad, 'PAD 未找到'
tables = re.findall(r'<table id="([^"]+)">', seg)
assert len(tables) == 2 and OLD_BID in tables, ('tables', tables)
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', m_pad.group(1), '--as', 'user']), '删除 PAD')
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', OLD_BID, '--as', 'user']), '删除旧标签表')
xml = fetch('_xj16_v2_step2.xml')

# 同步 4.2 标签说明下拉（保持与 3.3.2.4 一致）
OLD_ENUM = '全部 / 过去36个月无需求 / 被替代,过去36个月无需求 / 需求下降 / 最小采购量限制 / 被替代,过去36个月有需求 / 过去36个月有需求 / 正常'
NEW_ENUM = '全部 / 被替代，替代超过1年 / 被替代，替代未超过1年 / 未被替代 / 需求下降 / 最小采购量限制 / 正常'
assert xml.count(OLD_ENUM) == 1, ('enum count', xml.count(OLD_ENUM))
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'str_replace',
        '--pattern', OLD_ENUM, '--content', NEW_ENUM, '--as', 'user']), '同步 4.2 标签说明下拉')

final = fetch('_xj16_v2_final.xml')
print('VERIFY ROWS', len(re.findall(r'<tr>', final[final.find('3.3.2.4">'):final.find('3.3.3"')])))
