# -*- coding: utf-8 -*-
"""Build XML fragments for 收料计划 v3 (block-level patch, concise, inline translations, attachments)."""
import openpyxl, zipfile, xml.etree.ElementTree as ET, html

BASE = r"D:\数策\捷豹路虎项目"
SOW_DOCX = BASE + r"\项目基础材料\JLR China Project SoW_CJLR Parts Supply Chain Management System_20260805.docx"
PEND = BASE + r"\项目产出\CSPP待完成需求优先级与迭代计划_20261227.xlsx"

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def tc_lines(tc):
    out = []
    for p in tc.findall(W + 'p'):
        parts = []
        for el in p.iter():
            if el.tag == W + 't':
                parts.append(el.text or '')
            elif el.tag in (W + 'br', W + 'cr'):
                parts.append('\n')
        s = ''.join(parts).strip()
        if s:
            out.extend(x.strip() for x in s.split('\n') if x.strip())
    return out

z = zipfile.ZipFile(SOW_DOCX)
body = ET.fromstring(z.read('word/document.xml')).find(W + 'body')
target = None
for tb in [el for el in body if el.tag == W + 'tbl']:
    trs = tb.findall(W + 'tr')
    if trs:
        hdr = [''.join(t.text or '' for t in tc.iter(W + 't')).strip() for tc in trs[0].findall(W + 'tc')]
        if hdr[:2] == ['Milestone', 'Description']:
            target = tb
            break
strs = target.findall(W + 'tr')
assert len(strs) == 5

paras_all = []
for p in [el for el in body if el.tag == W + 'p']:
    txt = ''.join(t.text or '' for t in p.iter(W + 't')).strip()
    if txt:
        paras_all.append(txt)
note_en = next(s for s in paras_all if s.startswith('Note: Before any payment is released'))

def e(s):
    return html.escape(str(s) if s is not None else '', quote=False)

def tbl(headers, rows, widths):
    cg = '<colgroup>' + ''.join(f'<col width="{w}"/>' for w in widths) + '</colgroup>'
    ths = ''.join(f'<th background-color="light-gray" vertical-align="top"><p>{e(h)}</p></th>' for h in headers)
    trs = ['<tr>' + ths + '</tr>']
    for r in rows:
        tds = []
        for cell in r:
            # cell may be list of paragraphs or a single string
            ps = cell if isinstance(cell, list) else [cell]
            inner = ''.join(f'<p>{e(p)}</p>' for p in ps)
            tds.append(f'<td vertical-align="top">{inner}</td>')
        trs.append('<tr>' + ''.join(tds) + '</tr>')
    return f'<table>{cg}<thead>{trs[0]}</thead><tbody>{"".join(trs[1:])}</tbody></table>'

cn_ms = {
    1: '需求与设计完成',
    2: '开发完成 & UAT 通过',
    3: '上线 & Hypercare 结束',
    4: '质保验收',
}
cn_desc = {
    1: '需求与系统设计文档完成并获批。',
    2: '开发活动完成，用户验收测试（UAT）通过并取得业务批准。',
    3: '生产环境部署成功，且 Hypercare 支持期结束。',
    4: '质保期完成。',
}
cn_deliv = {
    1: {'Business Requirements Document (BRD)': '业务需求文档',
        'Functional Specification Document (FSD)': '功能规格文档',
        'Technical Design Document (TDD)': '技术设计文档',
        'Architecture Diagrams': '架构图'},
    2: {'Source Code': '源代码',
        'System Test cases & results': '系统测试用例与结果',
        'UAT Test Cases and Results': 'UAT 测试用例与结果',
        'UAT Sign-off Document': 'UAT 签字确认文档'},
    3: {'Go-Live acceptance by project owner': '项目业主上线验收',
        'Hypercare support log': 'Hypercare 支持日志',
        'OAD': '运维架构文档',
        'KT Sign-off from Operation Team': '运维团队知识转移（KT）签字'},
    4: {'Warranty Acceptance Sign-off by project owner': '项目业主质保验收签字'},
}

# ================= CH1 =================
ch1 = []
ch1.append('<h2>一、付款里程碑收料材料（SoW 原文）</h2>')
ch1.append('<p>来源：SoW「Payment Milestones」章节原表及表后 Note，英文逐字摘自原文、下方紧随中文译文（SoW 原表共 4 个里程碑）。</p>')
rows1 = []
for i in range(1, 5):
    ms_lines = tc_lines(strs[i].findall(W + 'tc')[0])
    m_en = ' '.join(ms_lines)
    desc_en = ' '.join(tc_lines(strs[i].findall(W + 'tc')[1]))
    amt_en = ' '.join(tc_lines(strs[i].findall(W + 'tc')[2]))
    deliv_en = tc_lines(strs[i].findall(W + 'tc')[3])
    d_ps = []
    for d in deliv_en:
        assert d in cn_deliv[i], f"unmapped deliverable: {d}"
        d_ps.append(f"{d}（{cn_deliv[i][d]}）")
    rows1.append([
        [m_en, cn_ms[i]],
        [desc_en, cn_desc[i]],
        amt_en,
        d_ps,
    ])
ch1.append(tbl(['里程碑（Milestone）', '达成条件（Description）', '付款比例', '须提交材料（Deliverables）'],
               rows1, [215, 265, 125, 395]))
ch1.append(f'<p><b>通用前置条件（SoW 表后 Note 原文）</b>：{e(note_en)}</p>')
ch1.append('<p><b>译文</b>：任何款项支付前，对应里程碑须完全达成，且所有要求的支撑文档已提交并获批（用于归档与审计）；表内交付物仅为关键示例，其他必要项目文档须按 JLRC 项目治理要求一并纳入。</p>')

open(BASE + r'\PRD迭代3\_rc_v3_ch1.xml', 'w', encoding='utf-8', newline='\n').write('\n'.join(ch1))

# ================= CH2 =================
SOW_MAP = {
    "P01": ("否", "置换 S-F-68（库存资金占用分析）；SoW 无采购计划执行复盘口径"),
    "P02": ("是", "S-F-63①、S-F-58（订单满足率与 KPI 监控）"),
    "P03": ("是", "S-F-63②（丢失满足率零件原因分析）"),
    "P04": ("是", "S-F-61（库龄分析）"),
    "P05": ("是", "S-F-63③（end-to-end 订单满足时效）；新增 4 字段为课题表 R24 扩展"),
    "P06": ("是", "S-F-66（国产零件宽表）"),
    "P07": ("否", "置换 S-F-65（价格与销量分析）；SoW 无经销商异常需求报表"),
    "P08": ("是", "S-F-62（库存周转 DOH 与周转率、呆滞原因）"),
    "P09": ("是", "S-F-58、S-F-55（三大 KPI 常态化核算与全局库存可视化）"),
    "P11": ("否", "运维协同；SoW 未约定正式库同步 UAT"),
    "P12": ("否", "SoW 未提 3C 免办；相近条款 S-F-36 仅约束危险品仓配"),
    "P17": ("部分", "S-F-15（手工选择 / 多模型择优）；批量排除与批量改模型为扩展"),
    "P18": ("否", "SoW S-F-9 / S-F-22 含需求衰减与 10 年预测，衰减系数配置页为新增"),
    "P21": ("否", "SoW 无按主数据属性配置公式筛选及策略名称展示要求"),
    "P26": ("部分", "S-F-11（供应商交付提前期）、S-F-28（LT 及波动维护）；默认/分位数取值方式为新增"),
    "P28": ("部分", "S-F-38（划定可互通调拨仓库群组、限定调拨范围）；按工厂范围为具体化"),
    "P30": ("是", "S-F-17（历史需求数据管理与清洗）、S-F-2（历史销量汇总）"),
    "P35": ("部分", "S-F-22（10 年长期预测）、S-F-5（替代链）；0 值展示与被替代件查询为细化"),
    "P36": ("否", "SoW 未规定订单日期字段精度"),
    "P37": ("部分", "S-F-17（异常销量清洗）；独立清洗记录功能为其留痕扩展"),
    "P38": ("否", "SoW 未提 trim level 数据落表与应用"),
    "P39": ("否", "SoW 未规定预测页面默认排序"),
    "P45": ("部分", "S-F-19（经销商、贸易商双渠道独立测算）；手动关闭/批量调整 trader 结果为新增"),
    "P46": ("部分", "S-F-15（模型管理与选择）；TFT/XGBoost/LightGBM 分组精细化研究为待决策"),
    "P47": ("是", "S-F-27（分层配置全公司/单仓/单品服务满足率）；经验值初始化与仿真为细化"),
    "P48": ("否", "SoW 无兜底策略页面配置要求；相近条款 S-F-33 备货规则定义"),
    "P10": ("否", "SoW S-F-18 要求预测数据可导出；模板与文案统一属 UAT 一致性整改"),
    "P13": ("部分", "SoW S-F-22 / S-F-32 含长期预测与审批版本管理；不通过状态流转属 UAT 补充"),
    "P14": ("否", "SoW S-F-48 要求采购数量调整后必须审批；本项为流程放宽/简化"),
    "P15": ("否", "SoW 未规定交货时间控件形态"),
    "P19": ("部分", "S-F-12（配件与供应商关联关系）；显示名称、批量更新、空白查询为 UAT 优化"),
    "P22": ("部分", "S-F-22（按年度滚动 10 年预测）；按年列表展示为 UAT 优化"),
    "P24": ("否", "SoW S-F-84 / S-F-86 有向 SAP/IPOS 传输订单与预测信息；快照列表化为 UAT 优化"),
    "P25": ("部分", "S-F-21、S-F-76（无历史件按相似车型/零件类比预测）；6 点规则为 UAT 细化"),
    "P29": ("部分", "S-F-56（短缺与过量预警消息推送）；DMS 邮件字段与 4 类预测通知为扩展"),
    "P31": ("否", "SoW 未规定调拨计划导出状态查询"),
    "P32": ("否", "SoW 未规定采购计划拦截原因枚举查询"),
    "P33": ("是", "S-F-18（所有预测数据支持文件导出用于业务复盘）"),
    "P34": ("是", "S-F-13（BOM 配件+车型数据维护）、S-F-82（IPOS 主数据含 BOM）"),
    "P41": ("否", "SoW 未规定菜单分级结构"),
    "P42": ("否", "SoW 未规定 ATB / BB 入口合并方式"),
    "P43": ("部分", "S-F-23（留存模型版本与历史预测快照）；变更前后对比展示为新增"),
    "P44": ("是", "S-F-5（替代关系生成替代链）、S-F-82（IPOS 主数据含替代关系）"),
    "P16": ("否", "SoW S-F-16 为模型参数修正；预测结果人工调整与批量导入为课题表+UAT 新增"),
    "P20": ("部分", "S-F-3（配件主数据维护）；字段增删与总成子件标签为 UAT/课题表调整"),
    "P23": ("否", "SoW S-F-82 仅约束 IPOS 离线导入；创建计划/配件组批量导入为新增"),
    "P27": ("否", "SoW 无建储风控线概念；相近条款 S-F-29 安全库存 / S-F-30 Min/Max"),
    "P40": ("部分", "S-F-23（按月滚动并留存模型版本、历史预测快照）；建储版本号与定时任务时刻表为新增"),
}

w2 = openpyxl.load_workbook(PEND, data_only=True)
req = [r for r in w2['需求计划'].iter_rows(min_row=2, values_only=True)
       if r[0] is not None and str(r[0]).startswith('P')]
assert len(req) == 48

def group_of(src):
    s = str(src)
    if '报表清单' in s:
        return '报表清单'
    i_t, i_u = s.find('课题表'), s.find('UAT')
    return '课题表' if (i_t != -1 and (i_u == -1 or i_t < i_u)) else 'UAT问题跟踪表'

groups = {'报表清单': [], '课题表': [], 'UAT问题跟踪表': []}
for r in req:
    groups[group_of(r[5])].append(r)
assert [len(v) for v in groups.values()] == [9, 20, 19]

ch2 = []
ch2.append('<h2>二、目前待完成需求（按需求来源分块，标注 SoW 归属）</h2>')
ch2.append('<ul>'
           '<li><b>范围</b>：共 48 项（SoW 对照：是 12 / 部分 15 / 否 21）。SoW 详细需求以 kick-off 后 workshop 定稿为准（4.1 R02），workshop/课题表/UAT 新增项一并纳入。</li>'
           '<li><b>分块与合并</b>：按报表清单 / 课题表 / UAT 三个来源分块；跨来源合并的 5 项按首要来源归入对应模块，合并明细见「来源与合并备注」。源文件见文末附件。</li>'
           '</ul>')
COLS2 = ['编号', '优先级', '类别', '需求/事项名称', '需求要点', '来源与合并备注', '是否SoW要求', 'SoW对照说明', '负责人']
W2 = [42, 48, 76, 130, 200, 185, 62, 185, 56]
for sec_no, gname in enumerate(['报表清单', '课题表', 'UAT问题跟踪表'], start=1):
    ch2.append(f'<h3>2.{sec_no} 来源：{gname}（{len(groups[gname])} 项）</h3>')
    trows = []
    for r in groups[gname]:
        pid, pri, cat, name, point, src, merge, it, period, owner, days, accept, note = r[:13]
        src_txt = f"{src}（{merge}）" if merge and merge != '无合并' else src
        flag, why = SOW_MAP[pid]
        trows.append([pid, pri, cat, name, point, src_txt, flag, why, owner])
    ch2.append(tbl(COLS2, trows, W2))

open(BASE + r'\PRD迭代3\_rc_v3_ch2.xml', 'w', encoding='utf-8', newline='\n').write('\n'.join(ch2))

# ================= CH3 + 附件 =================
ch3 = []
ch3.append('<h2>三、1 月底收料（需求确认）计划</h2>')
ch3.append('<ul>'
           '<li><b>范围</b>（仅需求确认，不含开发/测试）：P01–P09 共 9 张报表 PRD 定稿 ＋ P10 导出模板与全站文案统一清单核对；P11 为运维协同配套。其余 P12–P48 自 2 月起确认。</li>'
           '<li><b>节点</b>：9 张报表 <b>2027-01-24 初稿齐套、2027-01-31 评审定稿</b>；P10 于 2027-01-10 完成，P11 于 2027-01-24 确认。</li>'
           '</ul>')
jan_ids = [f"P{i:02d}" for i in range(1, 10)] + ["P10", "P11"]
jan_map = {r[0]: r for r in req}
rows3 = []
for pid in jan_ids:
    r = jan_map[pid]
    name, owner, accept = r[3], r[9], r[11]
    deliver = accept if pid != 'P11' else '同步机制与责任人确认（运维协同配套）'
    due = '2027-01-24 初稿 / 2027-01-31 定稿' if pid in jan_ids[:9] else ('2027-01-10' if pid == 'P10' else '2027-01-24')
    flag, why = SOW_MAP[pid]
    rows3.append([pid, name, deliver, due, owner, flag, why])
ch3.append(tbl(['编号', '需求/事项', '确认产出', '完成节点', '负责人', '是否SoW要求', 'SoW对照说明'],
               rows3, [42, 130, 230, 145, 60, 62, 280]))
ch3.append('<ul>'
           '<li><b>双语交付要求</b>：SoW 规定所有交付文档采用中英文（All deliverables shall be in both simplified Chinese and English），归档收料前需确认是否按双语提交。</li>'
           '<li><b>评审人待确认</b>：源表未指定业务方评审签字人，执行前需与 JLRC Project Owner 对齐。</li>'
           '</ul>')

ch3.append('<h2>附：参考文件</h2>')
ch3.append('<p>本文引用的原始文件均已作为附件附在下方，点击卡片可预览或下载：</p>')
att_files = [
    (r"项目基础材料/JLR China Project SoW_CJLR Parts Supply Chain Management System_20260805.docx",
     "JLR China Project SoW_CJLR Parts Supply Chain Management System_20260805.docx"),
    (r"项目产出/CSPP待完成需求优先级与迭代计划_20261227.xlsx",
     "CSPP待完成需求优先级与迭代计划_20261227.xlsx"),
    (r"PRD迭代3/_ref_attachments/报表需求清单 (1).xlsx", "报表需求清单 (1).xlsx"),
    (r"PRD迭代3/_ref_attachments/JLRS课题表 (2).xlsx", "JLRS课题表 (2).xlsx"),
    (r"PRD迭代3/_ref_attachments/CSPP UAT 问题跟踪表-1208.xlsx", "CSPP UAT 问题跟踪表-1208.xlsx"),
]
import os
for rel, name in att_files:
    assert os.path.exists(BASE + '\\' + rel.replace('/', '\\')), rel
    ch3.append(f'<figure view-type="Card"><source path="@./{rel}" name="{html.escape(name, quote=True)}"/></figure>')

open(BASE + r'\PRD迭代3\_rc_v3_ch3.xml', 'w', encoding='utf-8', newline='\n').write('\n'.join(ch3))
print("v3 XML fragments written OK")
