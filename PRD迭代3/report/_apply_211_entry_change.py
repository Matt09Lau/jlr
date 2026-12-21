# -*- coding: utf-8 -*-
"""迭代8 2.1.1 功能位置与入口：写清入口变化 + 红框配图。
原入口：一次买断预测结果页「生成All time buy计划」（ATB）、长周期预测报表已审批「生成bridge buy计划」（BB）；
新入口：长周期预测报表已审批「生成计划」按钮一个弹窗切换两类计划，原 BB 按钮改名，原 ATB 入口下线。
"""
import json, subprocess, html, re, io
import xml.etree.ElementTree as ET

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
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


def update(cmd, content, block_id=None):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--doc-format', 'xml', '--content', content, '--as', 'user']
    if block_id:
        a += ['--block-id', block_id]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (block_id or '')[:14], '->', ok, '' if ok else str(d)[:400])
    return ok


def esc(s):
    return html.escape(str(s), quote=False)


def img(name, caption, width=2200, height=1150):
    return '<img path="@./%s" width="%d" height="%d" align="center" caption="%s"/>' % (
        name, width, height, html.escape(caption, quote=True))


# 新 2.1.1 正文：ol + 原入口图 + 新入口图
content = ''.join([
    '<ol>',
    '<li>%s</li>' % esc('原入口：All Time Buy 计划从「需求预测-一次买断预测结果」页的「生成All time buy计划」按钮生成；Bridge Buy 计划从「需求预测-长周期预测报表（已审批页签）」的「生成bridge buy计划」按钮生成。'),
    '<li>%s</li>' % esc('本次调整：原「生成bridge buy计划」按钮改名为「生成计划」，并合并两类计划——从长周期预测报表（已审批页签）勾选配件后点「生成计划」，在一个弹窗内选择 All Time Buy / Bridge Buy 生成；原「一次买断预测结果」页的「生成All time buy计划」入口下线。'),
    '<li>%s</li>' % esc('功能位置：需求预测-长周期预测报表（已审批页签）→「生成计划」；计划管理-All Time Buy 计划（计划审批）；报表-All time buy 跟踪报表（ATB 标签）。'),
    '</ol>',
    img('atb_entry_old_20261221.png', '原入口 · 一次买断预测结果页「生成All time buy计划」按钮（红框）'),
    img('atb_entry_new_20261221.png', '新入口 · 长周期预测报表（已审批）「生成计划」按钮（红框，由「生成bridge buy计划」改名并合并两类计划）'),
])
print('new content len', len(content))

doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))
root = ET.fromstring('<root>' + c + '</root>')
children = list(root)

h3_idx = None
for idx, el in enumerate(children):
    t = ''.join(el.itertext()).strip()
    if el.tag == 'h3' and t == '功能位置与入口':
        h3_idx = idx
        break
assert h3_idx is not None, 'h3 not found'
H3_ID = children[h3_idx].get('id')
li_el = children[h3_idx + 1]
img_el = children[h3_idx + 2]
first_li = list(li_el)[0]  # ol 容器无 id，用首个 li 作锚点
print('anchor h3', H3_ID)
print('li', li_el.tag, li_el.get('id'), ''.join(li_el.itertext()).strip()[:60])
print('img', img_el.tag, img_el.get('id'), img_el.get('name'))
assert li_el.tag == 'ol' and img_el.tag == 'img', 'unexpected structure'

# 先插到原 li 后，再删原 li 与原图
ok = update('block_insert_after', content, block_id=first_li.get('id'))
assert ok, 'insert failed'
ok = update('block_delete', '', block_id=img_el.get('id'))
assert ok, 'delete old img failed'
for li in list(li_el):
    ok = update('block_delete', '', block_id=li.get('id'))
    assert ok, 'delete old li failed'

doc2 = fetch()
c2 = doc2['content']
io.open('_i8_211_after.xml', 'w', encoding='utf-8').write(c2)
print('REV_AFTER', doc2.get('revision_id'))

root2 = ET.fromstring('<root>' + c2 + '</root>')
ch2 = list(root2)
on = False
for el in ch2:
    t = ''.join(el.itertext()).strip()
    if el.tag == 'h3' and t == '功能位置与入口':
        on = True
        print('==', el.tag, t)
        continue
    if on:
        if el.tag == 'h3':
            break
        if el.tag == 'ol':
            for li in el.iter('li'):
                print('  li', ''.join(li.itertext()).strip()[:95])
        elif el.tag == 'img':
            print('  img', el.get('name'), '|', (el.get('caption') or '').strip()[:80])
        else:
            print(' ', el.tag, t[:80])

print('--- checks ---')
i = c2.find('seq-marker="2.1.1"'); j = c2.find('seq-marker="2.1.2"')
seg = c2[i:j]
for kw in ['生成All time buy计划', '生成bridge buy计划', '改名为「生成计划」', '生成计划', '红框', 'atb_entry_old_20261221.png', 'atb_entry_new_20261221.png']:
    print(' ', kw, kw in seg)
print('2.2 intact:', '2.2.3.2' in c2, ' 2.3 intact:', '历史数据上传自动同步' in c2)
