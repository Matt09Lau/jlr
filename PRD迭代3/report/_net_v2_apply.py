# -*- coding: utf-8 -*-
"""V2 定点改稿：3.3 双预测源、新增 3.4 库存标签专章、重建 3.5 输出表（紫色超链接）。"""
import json, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v2_content import (INTRO_33, INTRO_332, INTRO_36, calc_formula_ol,
                             output_table_xml, tag_logic_section)

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'


def cli(args, stdin=None):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def check(d, tag):
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + tag + ' | ' + str(d.get('error') or str(d)[:180]))
    assert ok, (tag, d)


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']['content']


def rep(bid, content, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
               '--content', content, '--block-id', bid, '--as', 'user']), tag)


def ins_after(bid, content, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
               '--content', content, '--block-id', bid, '--as', 'user']), tag)


def delete(bid, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--block-id', bid, '--as', 'user']), tag)


def delete_range(b1, b2, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--start-block-id', b1, '--end-block-id', b2, '--as', 'user']), tag)


# 1) 3.3 引导语、公式、实例引导语
rep('doxcnK9PsdVNQEYUNspWFr7Ucad', '<p>' + INTRO_33 + '</p>', '3.3 intro')
delete_range('doxcneCghrxnBRfLsBNbT3FQrgc', 'doxcnZFB5ypeQ3cX6t61mJdMyWe', 'delete old 3.3.1 ol')
c = fetch()
import re
m = re.search(r'<ol>\s*</ol>', c)
if m:
    print('empty <ol> remains, deleting')
# 插新 ol 到 3.3.1 标题之后
ins_after('doxcn3j7RM3YQ9BnmOZ8H4FYz6J', calc_formula_ol(), '3.3.1 new ol')
c = fetch()
ols = re.findall(r'<ol>([\s\S]*?)</ol>', c[c.find('seq-marker="3.3.1"'):c.find('seq-marker="3.3.2"')])
print('3.3.1 ol count', len(ols), 'li', len(re.findall(r'<li\b', ols[0])) if ols else 0,
      'links', ols[0].count('?sheet=') if ols else 0)
if len(ols) > 1:
    # 删除残留的空 ol（位于新 ol 之后、3.3.2 之前）
    empty = re.search(r'<ol>\s*</ol>', c[c.find('seq-marker="3.3.1"'):c.find('seq-marker="3.3.2"')])
    if empty:
        # 空 ol 无 id，用 str_replace 无法删块；查其父块或留下的 li id
        print('WARN empty ol present')
rep('doxcnh4TIxtcPGxc9gVF1h86eMh', '<p>' + INTRO_332 + '</p>', '3.3.2 intro')

# 2) 章节号顺延：旧 3.4 计算输出→3.5，旧 3.5 计算实例→3.6
rep('doxcnr1KJEdnNh7nrjF9mlk59We', '<h2 seq="auto" seq-level="auto" seq-marker="3.6">计算实例</h2>', '3.5->3.6')
rep('doxcnwg3zoouVLxh5mUL5M7H9ue', '<h2 seq="auto" seq-level="auto" seq-marker="3.5">计算输出</h2>', '3.4->3.5')

# 3) 插入新的 3.4 库存标签与预警判断逻辑（在 3.3.2 sheet 之后）
ins_after('doxcnfMAPH2Gd5bjxPQ01KVgt7d', tag_logic_section(), 'insert 3.4 tag logic')

# 4) 重建 3.5 输出表（紫色超链接 + 更新示例值）
c = fetch()
m = re.search(r'<h2 id="([^"]+)"[^>]*seq-marker="3\.5">计算输出</h2>', c)
assert m, '3.5 heading not found'
ins_after(m.group(1), output_table_xml(), 'insert new 3.5 output table')
c = fetch()
# 定位旧表（含 id doxcnb... 的旧 3.4 表已被推为 3.5 表）
old = 'doxcn5llRBtLylMWqdPxAQDfO4b'
assert ('<table id="%s">' % old) in c, 'old table not found'
# 新表插在标题后、旧表前；删除旧表
delete(old, 'delete old output table')

# 5) 3.6 计算实例引导语
c = fetch()
m = re.search(r'<h2 id="([^"]+)"[^>]*seq-marker="3\.6">计算实例</h2>', c)
assert m
m2 = re.search(r'<p id="([^"]+)">以 2 个具体配件展示本报表最终字段', c[m.end():])
assert m2
rep(m2.group(1), '<p>' + INTRO_36 + '</p>', '3.6 intro')

c = fetch()
open('_net_v2_after.xml', 'w', encoding='utf-8').write(c)
import html
p = re.sub(r'><', '>\n<', c)
open('_net_v2_after_pretty.xml', 'w', encoding='utf-8').write(p)
print('=== HEADINGS ===')
for i, l in enumerate(p.split('\n'), 1):
    if re.search(r'<(h[1-4]|title|table|sheet)\b', l):
        print(i, html.unescape(re.sub(r'<[^>]+>', '', l)).strip()[:100], '|', l.strip()[:120])
print('LINKS', c.count('?sheet='))
