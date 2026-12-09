# -*- coding: utf-8 -*-
"""生成 CSPP 权限项清单 Excel（权限项 × 3角色全勾选），标准库实现，无需 openpyxl。"""
import zipfile, os, datetime

ROLES = ['库存控制高级经理', '计划经理', '计划员']

# (一级分组, 二级菜单, 三级页面)
TREE = [
    ('顶部栏', '修改密码 - modify_pwd_view_action', ''),
    ('DM需求预测', '首页', ''),
    ('DM需求预测', '需求预测', '数据感知配置'),
    ('DM需求预测', '需求预测', '模型训练配置'),
    ('DM需求预测', '需求预测', '需求预测配置'),
    ('DM需求预测', '需求预测', '算法配置'),
    ('数据平台元数据', '首页', ''),
    ('数据平台元数据', '场景', ''),
    ('数据平台元数据', '数据源', ''),
    ('数据平台元数据', '基础模型', ''),
    ('数据平台元数据', '关联模型', ''),
    ('数据平台元数据', '目标模型', ''),
    ('数据平台元数据', '任务', ''),
    ('数据平台元数据', '任务执行记录', ''),
    ('CSPP', '【自测默认页面】', ''),
    ('CSPP', '基础数据管理', '配件主数据'),
    ('CSPP', '基础数据管理', '配件扩展属性'),
    ('CSPP', '基础数据管理', '仓库主数据'),
    ('CSPP', '基础数据管理', '配件组管理'),
    ('CSPP', '基础数据管理', '替代链'),
    ('CSPP', '基础数据管理', '替代链扩展属性'),
    ('CSPP', '基础数据管理', '全局参数'),
    ('CSPP', '基础数据管理', '备货规则'),
    ('CSPP', '基础数据管理', '供应商主数据'),
    ('CSPP', '基础数据管理', '供应商扩展属性'),
    ('CSPP', '基础数据管理', '配件与供应商关系'),
    ('CSPP', '基础数据管理', '计划层级管理'),
    ('CSPP', '基础数据管理', '经销商主数据'),
    ('CSPP', '基础数据管理', '告警邮箱配置'),
    ('CSPP', '基础数据管理', 'DMS经销商主数据'),
    ('CSPP', '需求预测', ''),
    ('CSPP', '历史需求处理', ''),
    ('CSPP', '隐藏菜单', ''),
    ('CSPP', '库存策略参数', ''),
    ('CSPP', '准确率报表', ''),
    ('CSPP', '计划管理', ''),
    ('CSPP', '业务监控报表', ''),
    ('CSPP', '导入任务', ''),
    ('CSPP', '导出任务', ''),
    ('CSPP', '异步导出配置', ''),
    ('CSPP', '帆软报表', ''),
    ('CSPP', 'test', ''),
    ('DM工具平台', '首页', ''),
    ('DM工具平台', 'DM工具平台', ''),
    ('资源', '地址库', ''),
    ('资源', '货币', ''),
    ('资源', '语言', ''),
    ('资源', '税率', ''),
    ('资源', '图标管理', ''),
    ('文件', '导入任务', ''),
    ('文件', '导出任务', ''),
    ('集成应用', '（无子项）', ''),
    ('消息', '频道管理', ''),
    ('消息', '邮件配置管理', ''),
    ('消息', '短信配置管理', ''),
    ('消息', '消息列表', ''),
    ('业务审计', '登录日志', ''),
    ('业务审计', '应用日志', ''),
    ('业务审计', '审计规则', ''),
    ('业务审计', '操作日志', ''),
    ('业务审计', '操作规则', ''),
    ('触发器', '执行任务', ''),
    ('触发器', '计划任务', ''),
    ('触发器', '触发任务', ''),
    ('系统配置', '全局配置', ''),
    ('系统配置', '应用配置', ''),
    ('管理中心', '用户', ''),
    ('管理中心', '合作伙伴', ''),
    ('管理中心', '组织架构', ''),
    ('管理中心', '角色与权限', '角色类型'),
    ('管理中心', '角色与权限', '数据权限'),
    ('管理中心', '角色与权限', '角色管理'),
    ('管理中心', '角色与权限', '数据权限项'),
    ('管理中心', '角色与权限', '系统权限'),
    ('应用中心', '首页', ''),
]

HEADERS = ['序号', '一级分组', '二级菜单', '三级页面', '权限项名称'] + ROLES

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def col(n):
    s = ''
    while n:
        n, r = divmod(n-1, 26)
        s = chr(65+r) + s
    return s

def c(ref, val, st, inline=True):
    if inline:
        return '<c r="%s" s="%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, st, esc(str(val)))
    return '<c r="%s" s="%d"><v>%s</v></c>' % (ref, st, val)

# 数据行
data_rows = []
for i, (g1, g2, g3) in enumerate(TREE, 1):
    name = g3 if g3 else g2
    data_rows.append([i, g1, g2, g3, name, '√', '√', '√'])

# 样式索引: 0默认 1表头 2普通 3隔行 4勾选绿 5序号居中
def style_for(r, colidx):
    if r == 0:
        return 1
    if colidx == 1:
        return 5
    if colidx >= 6:
        return 4
    return 2 if r % 2 == 1 else 3

xml = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
       '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
       '<dimension ref="A1:%s%d"/>' % (col(len(HEADERS)), len(data_rows)+1),
       '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
       '<sheetFormatPr defaultRowHeight="15"/>',
       '<cols><col min="1" max="1" width="6" customWidth="1"/><col min="2" max="2" width="18" customWidth="1"/>'
       '<col min="3" max="3" width="24" customWidth="1"/><col min="4" max="4" width="20" customWidth="1"/>'
       '<col min="5" max="5" width="30" customWidth="1"/>'
       '<col min="6" max="6" width="18" customWidth="1"/><col min="7" max="7" width="14" customWidth="1"/>'
       '<col min="8" max="8" width="14" customWidth="1"/></cols>',
       '<sheetData>']
xml.append('<row r="1" ht="26" customHeight="1">' + ''.join(
    c('%s1' % col(j+1), HEADERS[j], 1) for j in range(len(HEADERS))) + '</row>')
for i, row in enumerate(data_rows):
    rn = i + 2
    cells = ''.join(c('%s%d' % (col(j+1), rn), row[j], style_for(i+1, j+1)) for j in range(len(row)))
    xml.append('<row r="%d" ht="22" customHeight="1">%s</row>' % (rn, cells))
xml.append('</sheetData><autoFilter ref="A1:%s%d"/></worksheet>' % (col(len(HEADERS)), len(data_rows)+1))
sheet1 = ''.join(xml)

content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>'''
rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>'''
workbook = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="权限项清单" sheetId="1" r:id="rId1"/></sheets></workbook>'''
wb_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''
styles = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font></fonts>
<fills count="5"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF4472C4"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFF7F9FC"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFE2F0D9"/><bgColor indexed="64"/></patternFill></fill></fills>
<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>
<border><left style="thin"><color rgb="FF9BB0CC"/></left><right style="thin"><color rgb="FF9BB0CC"/></right><top style="thin"><color rgb="FF9BB0CC"/></top><bottom style="thin"><color rgb="FF9BB0CC"/></bottom><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="6">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'''

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '项目产出', 'CSPP权限项清单_3角色勾选.xlsx')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels)
    z.writestr('xl/workbook.xml', workbook)
    z.writestr('xl/_rels/workbook.xml.rels', wb_rels)
    z.writestr('xl/worksheets/sheet1.xml', sheet1)
    z.writestr('xl/styles.xml', styles)
print('saved:', out)
print('rows:', len(data_rows), 'size:', os.path.getsize(out))
import xml.etree.ElementTree as ET
with zipfile.ZipFile(out) as z:
    for n in z.namelist():
        if n.endswith('.xml') or n.endswith('.rels'):
            ET.fromstring(z.read(n))
print('XML validation: OK')
