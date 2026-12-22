# -*- coding: utf-8 -*-
"""为 PRD 3.4 计算输出表的取值逻辑补回原始报表链接（原始表+字段值）。"""
import io
import re
import json
import subprocess
import xml.etree.ElementTree as ET
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet='

# 原始表 -> sheet id（取自正文3.1链接）
SRC = {
    '配件主数据': '3qakMe',
    '预期库存表': '6JkGeU',
    'open PO': '7sXtZr',
    '采购在途 ASN': '12oFxK',
    'STO 建储结果': '0HWzeU',
    '替换关系（替代链）': '5XYzoH',
    '替代后历史销量表': '2gVfdJ',
    '常规预测-配件仓库级结果': 'U4c8ZW',
    '指标宽表': 'b5B2g9',
    '报表扩展信息': 'zIVASW',
}


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:400]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


def link(name):
    sid = SRC[name]
    return '<a href="%s%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (
        BASE, sid, escape(name))


def txt(t):
    return escape(t, quote=False)


def get_table(doc):
    c = doc['content']
    i = c.find('seq-marker="3.4"')
    j = c.find('seq-marker="3.5"')
    s = c[i:j]
    m = re.search(r'<table id="([^"]+)"', s)
    assert m, '3.4 table not found'
    tid = m.group(1)
    ts = i + m.start()
    te = c.find('</table>', ts) + len('</table>')
    return tid, c[ts:te]


def parse_rows(frag):
    tb = ET.fromstring(frag)
    rows = []
    for tr in tb.iter('tr'):
        tds = tr.findall('td')
        if not tds:
            continue
        rows.append([''.join(td.itertext()).strip() for td in tds])
    return rows


def build_table(rows):
    cols = '<colgroup><col width="50"/><col width="175"/><col width="400"/><col width="109"/></colgroup>'
    th = ('<thead><tr>'
          '<th vertical-align="top"><p><b>序号</b></p></th>'
          '<th vertical-align="top"><p><b>字段名</b></p></th>'
          '<th vertical-align="top"><p><b>取值逻辑</b></p></th>'
          '<th vertical-align="top"><p><b>示例值</b></p></th>'
          '</tr></thead>')
    trs = []
    for r in rows:
        seq, name, logic, sample = (r + ['', '', '', ''])[:4]
        trs.append('<tr>' + ''.join('<td vertical-align="top"><p>%s</p></td>' % x
                                   for x in [txt(seq), txt(name), logic, txt(sample)]) + '</tr>')
    return '<table>%s%s<tbody>%s</tbody></table>' % (cols, th, ''.join(trs))


def link_logic(name, logic):
    """依据字段名与取值逻辑文本，把其中的原始表名替换为超链接。"""
    # 依次尝试更长的表名（避免 open PO 等短名误替换）
    ordered = sorted(SRC.keys(), key=len, reverse=True)
    out = logic
    used = []
    for src in ordered:
        if src in out:
            out = out.replace(src, link(src))
            used.append(src)
    return out, used


doc = fetch()
tid, frag = get_table(doc)
rows = parse_rows(frag)
print('REV', doc['revision_id'], 'TABLE', tid, 'ROWS', len(rows))
assert len(rows) == 59

# 幂等：若已有链接则跳过
if '<a href=' in frag:
    print('ALREADY LINKED, skip')
else:
    new_rows = []
    total_links = 0
    for r in rows:
        seq, name, logic, sample = (r + ['', '', '', ''])[:4]
        new_logic, used = link_logic(name, logic)
        total_links += len(used)
        if used:
            print(seq, name, '->', used)
        new_rows.append([seq, name, new_logic, sample])
    print('TOTAL LINKS', total_links)
    assert total_links >= 20, 'link count too low'

    new_table = build_table(new_rows)
    rmpath = '_link34_refmap.json'
    io.open(rmpath, 'w', encoding='utf-8').write(
        json.dumps(doc.get('reference_map', {}), ensure_ascii=False))

    # 插新表 + 删旧表（表格单元格无法单独 block_replace）
    r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
             '--doc-format', 'xml', '--content', new_table, '--block-id', tid,
             '--reference-map', '@' + rmpath, '--as', 'user'])
    print('INSERT', json.dumps(r, ensure_ascii=False)[:300])
    assert r.get('ok'), r

    doc = fetch()
    new_tid, _ = get_table(doc)
    tabs = re.findall(r'<table id="([^"]+)"', doc['content'][
        doc['content'].find('seq-marker="3.4"'):doc['content'].find('seq-marker="3.5"')])
    print('TABLES AFTER INSERT', tabs)
    assert len(tabs) == 2 and tid in tabs
    r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--doc-format', 'xml', '--content', '', '--block-id', tid,
             '--as', 'user'])
    print('DELETE', json.dumps(r, ensure_ascii=False)[:300])
    assert r.get('ok'), r

doc = fetch()
tid2, frag2 = get_table(doc)
nlinks = frag2.count('<a href=')
print('FINAL REV', doc['revision_id'], 'ROWS', len(parse_rows(frag2)), 'LINKS', nlinks)
print('COMMENTS', sorted(doc.get('reference_map', {}).get('comments', {}).keys()))
io.open('_link34_after.xml', 'w', encoding='utf-8').write(doc['content'])
