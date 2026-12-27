# -*- coding: utf-8 -*-
"""V6 全网级 PRD 定点改稿。"""
import json, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v6_content import (INTRO_DEPTH_IDEA, INTRO_CASE, INTRO_TAGNOTE,
                             MANUAL_FIELD_DESC, INTRO_35, query_table, LINK_EXT)
from xml.sax.saxutils import escape as E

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
    print(('OK   ' if ok else 'FAIL ') + tag)
    assert ok, (tag, d)


def rep(bid, content, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
               '--content', content, '--block-id', bid, '--as', 'user']), tag)


def dele(bid, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--block-id', bid, '--as', 'user']), tag)


# 1) 3.3.1 思路交叉引用 + 案例引导语（提前到 2026/07/04）
rep('doxcnzRFAFz9ILyNgy2Ikpauhfe', '<p>' + INTRO_DEPTH_IDEA + '</p>', '3.3.1 idea ref')
rep('doxcndNdTa7d21xZmjbz0w7HD3g', '<p>' + INTRO_CASE + '</p>', '3.3.1.2 case intro')

# 2) 3.3.2.2 过剩判断统一 36 个月
rep('doxcnZBJoNp4vwXlq2XMcvBNpyh',
    '<p>' + E('本报表.过去36个月需求 ＞ 0 且 可用月数 ＞ 36个月，且 是否一次买断 ＝ 否 且 是否有活动 ＝ 否') + '</p>',
    '3.3.2.2 过剩 36个月')

# 3) 手工值归「标签说明」，不覆盖「库存标签」
dele('doxcn4ZOhFXdqVgaaRX6BTmiG6c', 'delete manual override in 3.3.2.3')
rep('doxcnn19Jah6KJLUByreS9c3cif', '<p>' + INTRO_TAGNOTE + '</p>', '3.3.2.4 manual tagnote')
rep('doxcnTOLaAqS9Ulp48L6ZvS5vmh', '<p>' + E(MANUAL_FIELD_DESC) + '</p>', '3.3.3 manual field desc')

# 4) 3.4 输出表：案例二示例值 + 库存标签/标签说明取值逻辑
pairs = [
    ('doxcnYsciODuoylGWik6SBxARkz', '2026/07/04', 'R01 数据日期'),
    ('doxcnTuYH6wq2i8od8efeQmNLLh', '460', 'R21 全网可用库存数量'),
    ('doxcnAXfMieL5fC81BvxGQp8E9T', '540', 'R24 全网预期库存数量'),
    ('doxcn89MySJhC0e4xHF0S2SzeOe', '48.12', 'R25 预期库存月数'),
    ('doxcnXnzVo2ocYBV3PE0pixC3Yf', '1443.59', 'R26 预期库存天数'),
    ('doxcnfF36LMdoRs93czAoAbtrqe', '40.01', 'R27 可用月数'),
    ('doxcnBL9gLH62G97P3dzsuIdYVe', '1200.25', 'R28 可用天数'),
    ('doxcnmmY5dBo5d2dJXNkMLFWtLe', '2026/07/20', 'R29 预计最快到货日期'),
    ('doxcnZFkSmJmU2RkSABfQpDUJ7m', '310', 'R42 过剩数量'),
]
for bid, v, tag in pairs:
    rep(bid, '<p>' + E(v) + '</p>', tag)
rep('doxcn9lYlkTxGoivZXUTE819p5f', '<p>' + E('见 3.3.2 库存标签与预警判断逻辑') + '</p>', 'R43 库存标签逻辑')
rep('doxcnRY4fIstDvbq2K35hx6odpb',
    '<p>' + E('见 3.3.2 标签说明；') + LINK_EXT + '.手工库存标签有值则优先取该值，否则按 7 行命中表输出</p>',
    'R44 标签说明逻辑')

# 5) 3.5 计算实例引导语
rep('doxcnvl4LTnft1HnUp7bEoigVoe', '<p>' + E(INTRO_35) + '</p>', '3.5 intro')

# 6) 4.2 查询细化
rep('doxcnivaWv0DVDSvJenZkfNDPKg', query_table(), '4.2 query table')
