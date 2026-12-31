# -*- coding: utf-8 -*-
"""迭代8 2.4：补齐 7 张设计稿截图到需求文档（2.4.1~2.4.4）"""
import json, subprocess, shutil, os, re, html, io, sys

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
SHOT = r'D:/数策/捷豹路虎项目/PRD迭代3/_shot'
DOC = 'LLMadLKAIodFwtxcUhBc3iw3nnc'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:400]
    return d['data']['document']


def update(cmd, content, block_id):
    d = cli(['docs', '+update', '--doc', DOC, '--command', cmd, '--block-id', block_id, '--doc-format', 'xml', '--content', content, '--as', 'user'])
    ok = d.get('ok') and d.get('data', {}).get('result') in ('success', 'partial_success')
    print('  update', cmd, block_id[:12], '->', ok)
    if not ok:
        print('  ERR', str(d)[:500])
    return ok


def esc(s):
    return html.escape(str(s), quote=True)


IMG_W = 1500
# (源文件, 目标文件名, 宽, 图题)
groups = [
    ('doxcnYnWOV35fS58ZXFCPMbetLT', [  # 2.4.1 引言段后
        ('preplan_24_reg_modal_20261220.png', 'iter8_preplan_reg_20261220.png', IMG_W,
         '图 2.4-1　预计划 · 登记弹窗（登记日期默认当天可修改，登记原因最多 20 字）'),
    ]),
    ('doxcnKIiQhVKl1X2qGkoXo4O5ad', [  # 2.4.2 标题后
        ('preplan_24_batch_unselected_20261220.png', 'iter8_preplan_batch_unsel_20261220.png', 620,
         '图 2.4-2　批量圆整弹窗 · 未勾选零件（当前查询条件下共 100 个零件，对全部执行）'),
        ('preplan_24_batch_selected_20261220.png', 'iter8_preplan_batch_sel_20261220.png', 620,
         '图 2.4-3　批量圆整弹窗 · 已勾选零件（已选 2 个零件，仅对勾选零件执行）'),
    ]),
    ('doxcngKOJClVicshCR4pgshFqJc', [  # 2.4.3 标题后
        ('preplan_24_fclong_page_20261220.png', 'iter8_preplan_fclong_20261220.png', IMG_W,
         '图 2.4-4　长周期预测报表 · 查询区新增「采购组织」筛选（选项取配件主数据去重值 CJLR / JLRC）'),
        ('preplan_24_preplan_filtered_20261220.png', 'iter8_preplan_list_20261220.png', IMG_W,
         '图 2.4-5　预计划 · 查询区新增「采购组织」「登记日期」筛选（示例：采购组织＝JLRC，共 8 条）'),
    ]),
    ('doxcnGGN2GqNXI3VnoTHoRrVxbd', [  # 2.4.4 引言段后
        ('preplan_24_gen_modal_20261220.png', 'iter8_preplan_gen_modal_20261220.png', IMG_W,
         '图 2.4-6　生成预计划弹窗 · 按配件展示命中拦截条件及兜底方案（未命中显示「—」，命中行高亮）'),
        ('preplan_24_detail_20261220.png', 'iter8_preplan_detail_20261220.png', IMG_W,
         '图 2.4-7　预计划计算详情 · 命中拦截的配件展示兜底说明并照常算出计划数量'),
    ]),
]

# 拷贝截图到 report 目录（@./ 相对该目录）
for _, items in groups:
    for src, dst, w, cap in items:
        shutil.copyfile(os.path.join(SHOT, src), os.path.join(BASE, dst))
        print('copied', dst, os.path.getsize(os.path.join(BASE, dst)))

doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))

if c.count('图 2.4-1　预计划 · 登记弹窗') or c.count('iter8_preplan_reg_20261220.png'):
    print('SKIP: images already embedded')
    sys.exit(0)

for anchor, items in groups:
    assert 'id="%s"' % anchor in c, 'anchor missing ' + anchor
    content = ''.join('<img path="@./%s" width="%d" caption="%s"/>' % (dst, w, esc(cap)) for src, dst, w, cap in items)
    io.open(os.path.join(BASE, '_tmp_img_%s.xml' % anchor[-6:]), 'w', encoding='utf-8').write(content)
    ok = update('block_insert_after', content, anchor)
    assert ok, 'insert failed ' + anchor

# 终检
doc2 = fetch()
c2 = doc2['content']
print('REV_AFTER', doc2.get('revision_id'))
plain = html.unescape(re.sub('<[^>]+>', '', c2))
for n in range(1, 8):
    tag = '图 2.4-%d' % n
    print(' ', tag, 'count', plain.count(tag))
for _, items in groups:
    for src, dst, w, cap in items:
        print(' ', dst, 'img', c2.count(dst), 'caption', plain.count(cap[:14]))
# 段落顺序检查：2.4.1 图在表之前
i_reg = c2.find('iter8_preplan_reg_20261220.png'); i_tab = c2.find('预计划的人工登记日期')
print('2.4.1 img before table:', 0 < i_reg < i_tab)
print('OK')
