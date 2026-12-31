# -*- coding: utf-8 -*-
"""V5 库存深度定点改稿：指标与思路、简化公式、当年逐月+跨年逐年、案例值同步。"""
import json, re, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v5_content import (INTRO_DEPTH_METRICS, INTRO_DEPTH_IDEA,
                             CALC_FORMULA_ITEMS, INTRO_CASE, INTRO_35)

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


# 1) 3.3.2 先输出指标、再核心思路
rep('doxcn7w6ujcoHZKkOlGL6BBOSNc',
    '<p>' + INTRO_DEPTH_METRICS + '</p><p>' + INTRO_DEPTH_IDEA + '</p>',
    '3.3.2 指标与核心思路')

# 2) 3.3.2.1 公式简化为 5 条（删旧 10 条 ol，插新 ol）
OLD_LIS = [
    'doxcnmNDzDiu4XXEH0yNunLcgEf', 'doxcnM9kfWJgNeEn0IWHmQG9rpf',
    'doxcnyYrVX42QEgy45szttGQIbd', 'doxcnh87QPhIGd3H7A1VX4uMdOb',
    'doxcngOm1tW5PNls3XPBYrAz9td', 'doxcngMEwAZwuk7pU5MxgWFN2sg',
    'doxcnsEXpmPsApliXzKsSWBxzrf', 'doxcnX5g4KTsyBF0FwTN5uheEGd',
    'doxcnRcyteZnz6L6QQyOov42FFN', 'doxcnhfhLz9tkRgGMi7CfkXW58c',
]
delete_range(OLD_LIS[0], OLD_LIS[-1], 'delete old 10 li')
ins_after('doxcncD5QEEieQCXdw1ZOzQaK9d',
          '<ol>' + ''.join('<li>' + x + '</li>' for x in CALC_FORMULA_ITEMS) + '</ol>',
          'insert simplified 5 li')

# 3) 3.3.2.2 案例引导语
rep('doxcn5jmByINVXVyFVn3rP2zHIH', '<p>' + INTRO_CASE + '</p>', '3.3.2.2 case intro')

# 4) 3.4 输出表 4 项示例值与取值逻辑
rep('doxcn19TbwjVjmE08WVqh49dskb',
    '<p>见 3.3.2 库存深度（预测扣减）：起扣库存＝本报表.全网预期库存数量；当年剩余逐月取常规预测-配件级结果月度预测，跨年 9 年取长周期预测结果「1年预测」~「9年预测」（均人工调整优先）；预测合计＝0 记 -1；保留 2 位小数</p>',
    '3.4 R25 logic')
rep('doxcnTKcMmlW01HZj2JxwtC4Agh', '<p>27.56</p>', '3.4 R25 value')
rep('doxcn3df0USZ0GNT1vZsS1Ybu6b', '<p>826.68</p>', '3.4 R26 value')
rep('doxcnloXp3aXqsfEGyLIHNv8fmh', '<p>19.43</p>', '3.4 R27 value')
rep('doxcnTEecaZNVzDNNYI65g25ufc', '<p>582.87</p>', '3.4 R28 value')

# 5) 3.5 计算实例引导语
rep('doxcnX0fSgvQDy54lCzGciQ2LfH', '<p>' + INTRO_35 + '</p>', '3.5 intro')

c = fetch()
open('_net_v5_final.xml', 'w', encoding='utf-8').write(c)
print('LINKS', c.count('?sheet='), '| old values',
      {k: c.count(k) for k in ['581.90', '825.72', '19.40', '27.52']})
