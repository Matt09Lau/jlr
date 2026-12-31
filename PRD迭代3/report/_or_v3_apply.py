# -*- coding: utf-8 -*-
"""清空 VRCMdVT43oj0aWxkZGacSYIjnkc 旧内容并写入重排后的两章（只删顶层块与 li）。"""
import json
import re
import subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'VRCMdVT43oj0aWxkZGacSYIjnkc'
TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9-]*)([^>]*?)(/?)>')


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    j = json.loads(r.stdout)
    assert j.get('ok'), (args[-3:], j)
    return j


def fetch(path):
    j = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    d = j['data']['document']
    open(path, 'w', encoding='utf-8').write(d['content'])
    return d['revision_id'], d['content']


def removable_ids(xml):
    """顶层块 + ul/ol 直属 li 的 block id（不含 title）。"""
    stack, out = [], []
    for m in TAG.finditer(xml):
        c, n, a, sc = m.group(1), m.group(2), m.group(3), m.group(4)
        if c:
            if stack and stack[-1][0] == n:
                stack.pop()
        elif not sc:
            bid = re.search(r'id="(doxcn[^"]+)"', a)
            depth = len(stack)
            if (depth == 0 and n in ('h1', 'h2', 'h3', 'p', 'table', 'ul', 'ol')) or (
                    depth == 1 and n == 'li' and stack[0][0] in ('ul', 'ol')):
                if bid:
                    out.append(bid.group(1))
            stack.append((n, m.start()))
    return out


rev, xml = fetch('_or_v3_before.xml')
ids = removable_ids(xml)
print('BEFORE REV', rev, 'TOP BLOCK IDS', len(ids), 'LEN', len(xml), flush=True)

for k, bid in enumerate(reversed(ids), 1):
    j = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--block-id', bid, '--as', 'user'])
    print('DEL', k, '/', len(ids), bid, 'REV', j['data']['document']['revision_id'], flush=True)

rev, xml = fetch('_or_v3_cleared.xml')
print('CLEARED REV', rev, 'REMAIN IDS', removable_ids(xml), 'LEN', len(xml), flush=True)

j = cli(['docs', '+update', '--doc', DOC, '--command', 'append',
         '--doc-format', 'xml', '--content', '@_or_v3_new.xml', '--as', 'user'])
print('APPEND REV', j['data']['document']['revision_id'], j['data'].get('result'), flush=True)

rev, xml = fetch('_or_v3_final.xml')
print('FINAL REV', rev, 'LEN', len(xml), flush=True)
print('H1/H2', re.findall(r'<h[12] [^>]*>[^<]*</h[12]>', xml))
print('TABLES', xml.count('<table'), 'LINKS', xml.count('<a href='))
for kw in ['dwd_order_line_fillrate', '只做「否 → 是」', '不随后续 BO 表数据消除而消除',
           'BO打标日期', 'BO延迟天数', '75.00%', 'network loss fill',
           'is_denominator', '每日快照缓存']:
    print('OK  ' if kw in xml else 'MISS', kw)
