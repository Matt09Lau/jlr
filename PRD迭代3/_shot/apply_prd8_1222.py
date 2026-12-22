# -*- coding: utf-8 -*-
"""同步迭代8 PRD（HXicdjdZ2o77mCxLowAc20P7nIf）：
已审批按钮顺序与两个预计划按钮、计划类型 BB 前置、生成计划无小数；替换 4 张配图与 5 个文字块。
"""
import io, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = 'HXicdjdZ2o77mCxLowAc20P7nIf'
CLI = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd'

TEXT_REPS = [
    ('Ib1Rd1WmqoT2vFxlwtrcIt1Cn2e',
     '<li>在一个弹窗内选择 Bridge Buy / All Time Buy 生成；原「一次买断预测结果」页的「生成All time buy计划」入口下线。已审批页按钮顺序：导出全部模型数据、批量导入调整、批量圆整、生成预计划、全量生成预计划、生成计划。</li>'),
    ('Irexdklx7o5ZsyxMt9EcC0pInje',
     '<li>入口合并：ATB 与 BB 计划共用一个「生成计划」按钮、一个弹窗；弹窗内「计划类型」单选，枚举值：Bridge Buy / All Time Buy；未选类型时只显示提示、不展开配件明细，生成按钮禁用；明细中各年预测需求取整后展示，不出现小数。</li>'),
    ('Cp6udPnmqoHR6nxTwPPc9MQSnLd',
     '<li>All Time Buy：无需选年份，按各配件停产时间（EOP）自动确定买断区间（计划生成当年 ~ 停产年+9），区间外年份显示「—」，末列与末行为买断区间合计；逐年预测需求取整后展示，不出现小数。</li>'),
    ('XWiCd1aeIoiQrGxLXcmcb60HnDe',
     '<li>Bridge Buy：须先选买断年数，枚举值：1~10 年；按配件展示首年~所选末年区间的逐年预测需求与合计；未选年数时不展开明细、生成按钮禁用；逐年预测需求取整后展示，不出现小数。</li>'),
    ('Iokad8hSNooVzux3dFgcelB7nxb',
     '<li>生成范围：「生成预计划」须勾选零件，仅生成当前勾选的已审批零件；「全量生成预计划」无需勾选，直接对全部已审批零件生成，不受分页与当前页影响。</li>'),
]

IMG_REPS = [
    ('NlpxduhqBoyvl0xLauuc0wFln1c', 'prd8_entry_new_20261222.png', 2200,
     '新入口 · 长周期预测报表（已审批）「生成计划」按钮（红框，按钮顺序：导出全部模型数据 / 批量导入调整 / 批量圆整 / 生成预计划 / 全量生成预计划 / 生成计划）'),
    ('NfOPdKOGGoLzlExdIUicx3rhn7f', 'prd8_plan_type_20261222.png', 1240,
     '生成计划弹窗 · 计划类型（Bridge Buy / All Time Buy）'),
    ('PvridIRn6o0yXJxXb0vcOFjfnTe', 'prd8_plan_atb_20261222.png', 1240,
     '生成计划弹窗 · All Time Buy（按 EOP 年份，红框内逐年预测需求取整无小数）'),
    ('FGWIdRtVMo796PxrQvlchF48nXb', 'prd8_plan_bb_20261222.png', 1240,
     '生成计划弹窗 · Bridge Buy（按买断年数，逐年预测需求取整无小数）'),
]


def replace(bid, content, label):
    fn = '_prd8_1222_%s.xml' % label
    p = os.path.join(HERE, fn)
    io.open(p, 'w', encoding='utf-8').write(content)
    cmd = [CLI, 'docs', '+update', '--command', 'block_replace',
           '--doc', DOC, '--block-id', bid, '--content', '@' + p]
    r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace')
    ok = r.returncode == 0 and ('"ok": true' in r.stdout or '"ok":true' in r.stdout)
    print(('OK  ' if ok else 'FAIL'), label, bid, (r.stdout or r.stderr).strip()[:300].replace('\n', ' '))
    if not ok:
        raise SystemExit('block_replace failed: ' + label)


for bid, content in TEXT_REPS:
    replace(bid, content, 't_' + bid[:6])

for bid, fn, w, cap in IMG_REPS:
    content = '<img path="@./%s" width="%d" caption="%s"/>' % (fn, w, cap)
    replace(bid, content, 'i_' + bid[:6])

print('PRD8_APPLY_DONE')
