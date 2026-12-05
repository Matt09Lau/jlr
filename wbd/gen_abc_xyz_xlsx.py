# -*- coding: utf-8 -*-
"""用标准库生成 ABC/XYZ 分类页面清单 xlsx（无需 openpyxl）。"""
import zipfile, os

HEADERS = ['模块', '页面', 'ABC分类', 'XYZ分类']
ROWS = [
    ['基础数据管理', '备货规则（wh-abc，首页/仓库×分类核心页）', '✅ 表格列 + 筛选 + 计算说明', '✅ 表格列 + 筛选 + 规则说明'],
    ['计划管理', '采购计划（po-regular）', '✅ 筛选 + 表格列', '—'],
    ['计划管理', '历史采购计划（po-history）', '✅ 筛选 + 表格列', '—'],
    ['计划管理', '调拨计划（sto-week）', '✅ 筛选 + 详情弹窗', '—'],
    ['计划管理', '给仓库的预计调拨计划（sto-next，与调拨计划共用筛选）', '✅ 筛选', '—'],
    ['计划管理', '调拨计划汇总（sto-summary）', '✅ 筛选', '—'],
    ['需求预测', '预测结果页群（长周期、常规、仓库级、一次买断等）', '✅ 筛选 + 表格列 + 趋势/多模型弹窗 + 导出表头', '—'],
]

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def c(ref, val, st):
    return '<c r="%s" s="%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, st, esc(val))

def style_for(r, col):
    if r == 0:
        return 1
    v = ROWS[r - 1][col]
    base = 2 if r % 2 == 0 else 3  # 隔行底色
    if col == 2 and v.startswith('✅'):
        return 4
    if col == 3:
        return 5 if v.startswith('✅') else 6
    return base

# 组装 sheet1
xml = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
       '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
       '<dimension ref="A1:D%d"/>' % (len(ROWS) + 1),
       '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
       '<sheetFormatPr defaultRowHeight="15"/>',
       '<cols><col min="1" max="1" width="16" customWidth="1"/><col min="2" max="2" width="50" customWidth="1"/>'
       '<col min="3" max="3" width="46" customWidth="1"/><col min="4" max="4" width="46" customWidth="1"/></cols>',
       '<sheetData>']
xml.append('<row r="1" ht="24" customHeight="1">' + ''.join(
    c('%s1' % chr(65 + j), HEADERS[j], 1) for j in range(4)) + '</row>')
for i in range(len(ROWS)):
    rn = i + 2
    cells = ''.join(c('%s%d' % (chr(65 + j), rn), ROWS[i][j], style_for(i + 1, j)) for j in range(4))
    xml.append('<row r="%d" ht="34" customHeight="1">%s</row>' % (rn, cells))
xml.append('</sheetData></worksheet>')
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
<sheets><sheet name="页面清单" sheetId="1" r:id="rId1"/></sheets></workbook>'''

wb_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

styles = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="2">
<font><sz val="11"/><name val="Calibri"/></font>
<font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font>
</fonts>
<fills count="6">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF4472C4"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFF7F9FC"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFE2F0D9"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFCE4D6"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="2">
<border><left/><right/><top/><bottom/><diagonal/></border>
<border><left style="thin"><color rgb="FF9BB0CC"/></left><right style="thin"><color rgb="FF9BB0CC"/></right><top style="thin"><color rgb="FF9BB0CC"/></top><bottom style="thin"><color rgb="FF9BB0CC"/></bottom><diagonal/></border>
</borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="7">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="5" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>'''

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '项目产出', 'ABC_XYZ分类页面清单.xlsx')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels)
    z.writestr('xl/workbook.xml', workbook)
    z.writestr('xl/_rels/workbook.xml.rels', wb_rels)
    z.writestr('xl/worksheets/sheet1.xml', sheet1)
    z.writestr('xl/styles.xml', styles)
print('saved:', out)
print('size:', os.path.getsize(out))

# 验证：可被 zip 正常读取且 XML 合法
import xml.etree.ElementTree as ET
with zipfile.ZipFile(out) as z:
    for n in z.namelist():
        if n.endswith('.xml') or n.endswith('.rels'):
            ET.fromstring(z.read(n))
print('XML validation: OK')
