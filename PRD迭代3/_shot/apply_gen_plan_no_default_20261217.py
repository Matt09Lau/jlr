# -*- coding: utf-8 -*-
"""生成计划弹窗：取消默认选中、ATB 前置、未选中只显示引导；预计划弹窗加双份生成提示。
同步改 .workbuddy/vendor/template.html 与 前端设计稿/JLR_主数据前端设计稿.html（保持 LF）。
"""
import io

PATHS = [
    r'D:/数策/捷豹路虎项目/.workbuddy/vendor/template.html',
    r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html',
]

REPL = [
    # 1) 入口按钮：打开弹窗时清空计划类型，不再默认选中
    (
        '@click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'bb\'" title="须所选配件均审批通过后方可生成">生成计划</a-button>',
        '@click="fcGenPlanOpen=true;fcGenPlanDone=false;fcGenPlanType=\'\'" title="须所选配件均审批通过后方可生成">生成计划</a-button>',
    ),
    # 2) 单选顺序：All Time Buy 在前，Bridge Buy 在后
    (
        '<a-radio-button value="bb">Bridge Buy</a-radio-button>\n'
        '                      <a-radio-button value="atb">All Time Buy</a-radio-button>',
        '<a-radio-button value="atb">All Time Buy</a-radio-button>\n'
        '                      <a-radio-button value="bb">Bridge Buy</a-radio-button>',
    ),
    # 3) ATB 分支显式判定，未选中走空态引导
    (
        '<template v-else>\n'
        '                  <a-alert type="info" :show-icon="true" style="margin-bottom:14px;">\n'
        '                    <template #message>已选择 <b>{{ fcLongSel.length }}</b> 个配件（来自长周期预测报表已审批勾选行）。All Time Buy',
        '<template v-else-if="fcGenPlanType===\'atb\'">\n'
        '                  <a-alert type="info" :show-icon="true" style="margin-bottom:14px;">\n'
        '                    <template #message>已选择 <b>{{ fcLongSel.length }}</b> 个配件（来自长周期预测报表已审批勾选行）。All Time Buy',
    ),
    # 4) 追加未选中空态
    (
        "                    :scroll=\"{ x: 1386 }\" :locale=\"{emptyText:'请先在长周期预测报表中勾选配件'}\"/>\n"
        "                </template>\n"
        "\n"
        "                <div class=\"jlrs-modal-footer\">",
        "                    :scroll=\"{ x: 1386 }\" :locale=\"{emptyText:'请先在长周期预测报表中勾选配件'}\"/>\n"
        "                </template>\n"
        "                <template v-else>\n"
        "                  <a-empty description=\"请先选择计划类型（All Time Buy / Bridge Buy），选中后再展示对应配置项与配件明细\" />\n"
        "                </template>\n"
        "\n"
        "                <div class=\"jlrs-modal-footer\">",
    ),
    # 5) 生成按钮：未选中类型禁用 + 文案提示
    (
        '<a-button type="primary" :disabled="!fcLongSel.length || !fcLongSelApproved" @click="fcGenPlanConfirm">{{ fcGenPlanType===\'bb\' ? \'生成 Bridge Buy 计划\' : \'生成 All Time Buy 计划\' }}</a-button>',
        '<a-button type="primary" :disabled="!fcLongSel.length || !fcLongSelApproved || !fcGenPlanType" @click="fcGenPlanConfirm">{{ !fcGenPlanType ? \'请先选择计划类型\' : (fcGenPlanType===\'bb\' ? \'生成 Bridge Buy 计划\' : \'生成 All Time Buy 计划\') }}</a-button>',
    ),
    # 6) 状态变量默认值
    (
        "const fcGenPlanType = ref('bb');",
        "const fcGenPlanType = ref(''); // 不默认选中，须操作人员明确选择计划类型",
    ),
    # 7) 预计划弹窗：同时生成 10 年与按 EOP 买断两份预计划的提示
    (
        ':message="fcPreDesc + \'。下方按配件维度逐年展示 10 年预测值，末列为 10 年预测合计；预计划仅用于供应商数据同步，不实际生成采购 / 调拨计划，不进入审批与执行流程。\'"/>',
        ':message="fcPreDesc + \'。下方按配件维度逐年展示 10 年预测值，末列为 10 年预测合计；预计划仅用于供应商数据同步，不实际生成采购 / 调拨计划，不进入审批与执行流程。\'"/>\n'
        '                <a-alert type="warning" show-icon style="margin-bottom:12px;"\n'
        '                  message="生成时将同时产出两份预计划：① 按 10 年全周期生成的预计划；② 按 EOP 年份买断生成的预计划（买断区间为计划生成当年 ~ 停产年+9）。"/>',
    ),
]

for path in PATHS:
    s = io.open(path, encoding='utf-8', newline='').read()
    for i, (old, new) in enumerate(REPL, 1):
        cnt = s.count(old)
        if cnt != 1:
            raise SystemExit(f'[ABORT] {path} 替换#{i} 命中 {cnt} 次，预期 1 次:\n{old[:120]}')
        s = s.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    b = open(path, 'rb').read()
    print(f'[OK] {path} CRLF={b.count(bytes([13,10]))} LF={b.count(bytes([10]))}')
print('DONE')
