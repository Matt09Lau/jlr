# -*- coding: utf-8 -*-
"""V4 定点改稿：3.3 计算逻辑下沉、对齐分仓版写作风格、交叉引用同步。"""
import json, re, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v4_content import h, tag_logic_section_v4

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


def delete_range(b1, b2, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--start-block-id', b1, '--end-block-id', b2, '--as', 'user']), tag)


def find_heading(c, title, level=None):
    pat = (r'<(h%d)' % level if level else r'<(h[1-5])') + r'\s+id="([^"]+)"[^>]*>([^<]*' + re.escape(title) + r'[^<]*)</\1>'
    m = re.search(pat, c)
    assert m, 'heading not found: %s level=%s' % (title, level)
    return m.group(1), m.group(2)


def set_heading(title, old_level, level, marker, new_title=None):
    c = fetch()
    _, bid = find_heading(c, title, old_level)
    rep(bid, h(level, marker, new_title or title), 'heading %s -> %s %s' % (title, marker, level))


def replace_in_p(old, new, tag):
    c = fetch()
    hits = 0
    for m in re.finditer(r'<p id="([^"]+)">([\s\S]*?)</p>', c):
        bid, inner = m.group(1), m.group(2)
        if old in inner:
            rep(bid, '<p>' + inner.replace(old, new) + '</p>', '%s #%d' % (tag, hits + 1))
            hits += 1
    print('  replaced %d paragraphs for %s' % (hits, tag))
    assert hits > 0, 'no paragraph matched: ' + old


# 1) 新增 h2「3.3 计算逻辑」（插在 3.2 最后一段之后、原 3.2.1 之前）
ins_after('doxcnZTkZiTiIPECbwvOgxDPSMc', h(2, '3.3', '计算逻辑'), 'insert h2 3.3 计算逻辑')

# 2) 标题层级与编号整体下沉一级
set_heading('报表扩展信息新增字段', 3, 3, '3.3.1')
set_heading('库存深度（预测扣减）', 2, 3, '3.3.2')
set_heading('计算公式', 3, 4, '3.3.2.1')
set_heading('计算实例', 3, 4, '3.3.2.2')
set_heading('库存标签与预警判断逻辑', 2, 3, '3.3.3')
set_heading('计算输出', 2, 2, '3.4')
set_heading('计算实例', 2, 2, '3.5')

# 3) 重写 3.3.3 内容（删除原 3.4.1~3.4.3 全部块，插入分仓版风格内容）
c = fetch()
_, h_start = find_heading(c, '呆滞与过剩判定')
_, h_out = find_heading(c, '计算输出', 2)
i_warn = c.find('<h3 id="' + find_heading(c, '预期库存预警与可用预警')[1] + '"')
i_out = c.find('<h2 id="' + h_out + '"')
seg = c[i_warn:i_out]
m = re.search(r'<table id="([^"]+)">', seg)
assert m, 'last table of old 3.4.3 not found'
h_end = m.group(1)
delete_range(h_start, h_end, 'delete old 3.4.1~3.4.3 body')
_, h_tag = find_heading(fetch(), '库存标签与预警判断逻辑', 3)
ins_after(h_tag, tag_logic_section_v4(), 'insert 3.3.3 style-matched body')

# 4) 交叉引用同步
replace_in_p('见 3.5 计算输出', '见 3.4 计算输出', 'base info ref')
replace_in_p('无值按 3.4.2 系统判断', '无值按 3.3.3 系统判断', 'ext fields ref')
replace_in_p('详见 3.3.1 计算公式。', '详见 3.3.2.1 计算公式。', '3.3.2 intro ref')
replace_in_p('见 3.3 库存深度（预测扣减）', '见 3.3.2 库存深度（预测扣减）', '3.4 output depth refs')
replace_in_p('见 3.4 库存标签与预警判断逻辑', '见 3.3.3 库存标签与预警判断逻辑', '3.4 output tag refs')

c = fetch()
open('_net_v4_final.xml', 'w', encoding='utf-8').write(c)
p = re.sub(r'><', '>\n<', c)
open('_net_v4_final_pretty.xml', 'w', encoding='utf-8').write(p)
print('=== FINAL STRUCTURE ===')
for m in re.finditer(r'<(h[1-5])\b([^>]*)>(.*?)</\1>', c):
    t = re.sub(r'<[^>]+>', '', m.group(3))
    mk = re.search(r'seq-marker="([^"]+)"', m.group(2))
    print(m.group(1), mk.group(1) if mk else '', t)
print('LINKS', c.count('?sheet='), '| 待确认', c.count('【待确认'), '| old refs',
      {k: c.count(k) for k in ['见 3.5 计算输出', '见 3.4 库存标签与预警判断逻辑', '详见 3.3.1', '3.4.2 系统判断', '见 3.3 库存深度']})
