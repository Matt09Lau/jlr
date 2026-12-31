# -*- coding: utf-8 -*-
"""全网 PRD 全文口径重整：仓网维度 + 清除参考文档引用 + 3.3 层级调整"""
import json, subprocess, re
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DICT = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b'


def link(sheet, name):
    return '<a href="%s?sheet=%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (DICT, sheet, name)


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', cwd=WD)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']['content']


def rep(bid, content):
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
             '--doc-format', 'xml', '--content', content, '--block-id', bid, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + bid[:26] + ' | ' + content[:90])
    if not ok:
        print(str(d)[:500])
    assert ok, d


c = fetch()

# 0) 3.3 层级调整：h2 改名、删 h3 重复标题、h4→h3
rep('doxcn6in1Bhw6DGjNoR3sJR1JNf',
    '<h2 seq="auto" seq-level="auto" seq-marker="3.3">库存深度（预测扣减）</h2>')
d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--block-id', 'doxcnLG9Ojyf9e26XPMBeAWTvCf', '--as', 'user'])
assert d.get('ok'), d
print('OK   delete duplicate h3 3.3.1')
rep('doxcnCadZ7gPae5k1FMIuX8nsaf',
    '<h3 seq="auto" seq-level="auto" seq-marker="3.3.1">计算公式</h3>')
rep('doxcn3rxQ7rW3IlNolHqBo7u5ah',
    '<h3 seq="auto" seq-level="auto" seq-marker="3.3.2">计算实例</h3>')

# 1) 第1章背景
rep('doxcn6FDmUyjjtKviSM9KrOlyUY',
    '<p>' + escape('本报面向配件仓网级库存的计划与运营监控，按仓网维度（仓库共 3 个：CJDC、GB09、CN00）'
                   '汇总各仓网下全部仓库的库存与销量，一行一配件 × 仓网 × 数据日期，输出库存深度'
                   '（可用月数、可用天数等）、呆滞、过剩、库存标签与短缺/过量预警，'
                   '为全网补货、去库存与报废决策提供依据。') + '</p>')
rep('doxcnTdf8kwF8GcPpCLJr7lJCbd',
    '<p>' + escape('需求范围覆盖 S-F-56（短缺与过量预警）、S-F-64（多余 & 短缺分析）、'
                   'S-F-49（呆滞判定规则）、S-F-50（慢动 / 呆滞库存识别）、S-F-51（呆滞分析运行）。') + '</p>')

# 2) 第2章 报表基础信息表（3 个单元格）
rep('doxcn2Bjws0QPRPKGSdLb8L8xvh',
    '<p>' + escape('一行一配件 × 仓网（CJDC / GB09 / CN00）× 数据日期') + '</p>')
rep('doxcnJsFPXu2kkkB54LBTJwyPGe',
    '<p>' + escape('仓网维度，仓库共 3 个：CJDC、GB09、CN00；库存取对应仓网下全部仓库之和') + '</p>')
rep('doxcnkFRsI9eM1a2tFbbdGk1ICb',
    '<p>' + escape('输出字段') + '</p>')
rep('doxcnC9y2s6LIfaEPejRex9ou5f',
    '<p>' + escape('见 3.4 计算输出') + '</p>')

# 3) 3.2 取值范围
rep('doxcn6tZ0Hx5bgjhMURertGRqAg',
    '<p>配件全集取 ' + link('6JkGeU', '管道库存表') +
    escape('.material_code 去重后的全部配件；同一配件按仓网（CJDC / GB09 / CN00）分别汇总为 1 行，不再按仓网内单个仓库拆分。') + '</p>')
rep('doxcnYNlJULL3YWsKDeb26c5Gwh',
    '<p>' + escape('仓库范围为仓网维度，取值 CJDC、GB09、CN00 共 3 个；本报表所称「全网」均指对应仓网内的全部仓库，库存取该仓网下全部仓库库存之和。仓库编码以 ') +
    link('4RABEw', '仓库主数据') + escape('.warehouse_code 为准。') + '</p>')
rep('doxcnEL2GFee8CsHAB2ut9t83sd',
    '<p>' + escape('销量统一按本仓网的全网销量计算：取 ') + link('2gVfdJ', '替代后历史销量表') +
    escape(' 中 dimension＝material 的配件级全网销量；若仅有 dimension＝material_warehouse 的明细，'
           '则按配件号对本仓网内全部仓库求和。销量按配件实际销量统计，不汇总到最新替代件。') + '</p>')

# 4) 3.3 库存深度说明段（口径限定本仓网）
rep('doxcnebQ9f573iZIvuLwJLGUTxf',
    '<p>' + escape('库存深度即预期库存月数/天数、可用月数/天数，均以本仓网的全网预测数据逐月扣减得到，'
                   '不以历史加权月均销量作分母。预测取 ') +
    link('4VJOdu', '常规预测-配件级结果') +
    escape(' 未来 12 个自然月预测（有人工调整优先取人工调整值）。') + '</p>')

# 5) 3.5 计算实例说明
rep('doxcnZt3r1rRfQW3VL3iEcuh0yb',
    '<p>' + escape('以 2 个具体配件展示本报表最终字段（仓网 CJDC）：'
                   'LR062541（过剩，预测可耗尽）与 LR071494（呆滞，未来 12 个月预测合计为 0，'
                   '库存深度四项记 -1）；列序与上方计算输出表一致，公式格由内嵌表计算。') + '</p>')

# 6) 4.1 / 4.2
rep('doxcni24h31QnN5GlAKq7Rfxjdf',
    '<p>' + escape('列表按计算输出表的字段顺序展示，数据粒度为一行一配件 × 仓网（CJDC / GB09 / CN00）× 数据日期；'
                   '库存深度、呆滞、过剩、库存标签与预警按计算实例结果展示。') + '</p>')
rep('doxcn94mpHnkxBSYLNFRCRjENyb',
    '<p>' + escape('查询条件覆盖仓库（CJDC / GB09 / CN00）、采购组织、配件号、车型、库存标签、标签说明、'
                   '是否呆滞、是否过剩、预期库存预警、可用预警；各条件 AND 组合，支持查询、重置与导出。') + '</p>')

print('TEXT_REORG_DONE')
