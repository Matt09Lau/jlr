# -*- coding: utf-8 -*-
"""迭代8 2.3 历史数据上传自动同步：补充 PRD 内容。
背景：每日自动上传任务周末/节假日常客不上班失败，周一需手动补跑周末2天；链路 本地电脑→OSS→ODS→DWD 仅第一段通，需打通 OSS→ODS→DWD 自动入 Hive。
"""
import json, subprocess, html, re, io, sys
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


def update(cmd, content, block_id=None, start_block_id=None, end_block_id=None):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--doc-format', 'xml', '--content', content, '--as', 'user']
    if block_id:
        a += ['--block-id', block_id]
    if start_block_id:
        a += ['--start-block-id', start_block_id]
    if end_block_id:
        a += ['--end-block-id', end_block_id]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (block_id or start_block_id or '')[:14], '->', ok, '' if ok else str(d)[:400])
    return ok


def esc(s):
    return html.escape(str(s), quote=False)


def ol(items):
    return '<ol>' + ''.join('<li>%s</li>' % esc(x) for x in items) + '</ol>'


def table(headers, rows, widths):
    out = ['<table><colgroup>']
    for w in widths:
        out.append('<col width="%d"/>' % w)
    out.append('</colgroup><thead><tr>')
    for h in headers:
        out.append('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h))
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for cell in r:
            out.append('<td vertical-align="top"><p>%s</p></td>' % esc(cell))
        out.append('</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


parts = []

# 2.3.1 背景
parts.append('<h3 seq="auto" seq-level="auto">背景</h3>')
parts.append('<p>历史数据由客服每日从本地电脑上传，完整数据链路为：本地电脑 → OSS → ODS → DWD。目前只有第一段「本地电脑 → OSS」已打通：客服每日在本机执行自动上传任务，把数据文件传至 OSS。存在两个问题：</p>')
parts.append(ol([
    '上传依赖客服在岗：遇周末、节假日客服不上班，每日自动上传任务失败/漏传，需在周一人工补跑周末 2 天的数据。',
    'OSS 之后未打通：文件上传到 OSS 后不会自动进入 ODS、DWD（Hive），数据无法自动同步。',
]))

# 2.3.2 本次需求
parts.append('<h3 seq="auto" seq-level="auto">本次需求</h3>')
parts.append('<p>打通「本地电脑 → OSS → ODS → DWD」端到端链路，数据每日自动上传并同步入 Hive，周末、节假日无人值守，漏传或失败的数据可按数据日期补跑。各环节调整如下：</p>')
parts.append(table(
    ['环节', '现状', '本次需求'],
    [
        ['本地电脑 → OSS', '已打通：客服每日执行自动上传任务', '支持按数据日期补跑（含周末、节假日连续多天），补跑成功后自动触发后续同步'],
        ['OSS → ODS', '未打通', '按 OSS 文件的数据日期自动同步到 ODS 对应日期分区'],
        ['ODS → DWD', '未打通', '按既有清洗规则自动加工写入 DWD（Hive 表），按数据日期分区'],
    ],
    [120, 240, 380],
))

# 2.3.3 规则
parts.append('<h3 seq="auto" seq-level="auto">任务与补跑规则</h3>')
parts.append(ol([
    '数据日期：每份数据文件对应的业务日期（如 T-1 日），同时作为 OSS 存放目录、ODS/DWD 分区的日期字段。',
    '每日上传：按自然日执行，含周末、节假日；上传失败记录失败日期与原因并支持重试，不再依赖客服在岗操作。',
    '补跑：支持选择数据日期范围（可多选连续日期）重新上传，如周一一次性补跑周六、周日 2 天数据；补跑成功后自动串联 OSS → ODS → DWD，无需再单独操作后续环节。',
    '幂等：同一数据日期重跑时覆盖 ODS、DWD 对应日期分区，不产生重复数据；补跑可反复执行。',
    '失败处理：任一环节失败记录失败环节、数据日期与原因，支持按数据日期重跑；处理完成后该日期数据在 ODS、DWD 可用。',
]))

# 2.3.4 待确认
parts.append('<h3 seq="auto" seq-level="auto">待确认</h3>')
parts.append(ol([
    '周末、节假日上传任务的运行环境：本地电脑是否保持常开，或将上传脚本迁移至服务器/调度平台定时执行。',
    'OSS 文件数据日期的识别方式（目录名中的日期），以及 ODS、DWD 的目标表名与分区字段。',
    '补跑入口形态：沿用现有上传任务页面还是运维脚本；是否需要新增每日上传/同步状态查询页面（按数据日期展示成功、失败与重跑）。',
]))

content = ''.join(parts)
print('new content len', len(content))

doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))
root = ET.fromstring('<root>' + c + '</root>')
children = list(root)

h2_idx = None
for idx, el in enumerate(children):
    t = ''.join(el.itertext()).strip()
    if el.tag == 'h2' and t == '历史数据上传自动同步':
        h2_idx = idx
        break
assert h2_idx is not None, 'h2 not found'
H2_ID = children[h2_idx].get('id')
nxt = children[h2_idx + 1] if h2_idx + 1 < len(children) else None
print('h2 id', H2_ID, 'next', nxt.tag if nxt is not None else None, nxt.get('id') if nxt is not None else '')

if nxt is not None and nxt.tag == 'p' and not ''.join(nxt.itertext()).strip():
    ok = update('block_replace', content, block_id=nxt.get('id'))
    assert ok, 'replace empty p failed'
else:
    # 无空段落时直接插到 h2 后面
    ok = update('block_insert_after', content, block_id=H2_ID)
    assert ok, 'insert after h2 failed'

doc2 = fetch()
c2 = doc2['content']
io.open('_i8_23_after.xml', 'w', encoding='utf-8').write(c2)
print('REV_AFTER', doc2.get('revision_id'))

root2 = ET.fromstring('<root>' + c2 + '</root>')
ch2 = list(root2)
on = False
for el in ch2:
    t = ''.join(el.itertext()).strip()
    if el.tag == 'h2' and '历史数据上传自动同步' in t:
        on = True
        print('==', el.tag, t)
        continue
    if on:
        if el.tag == 'h2':
            break
        print('  ', el.tag, (el.get('id') or '')[:14], t[:70])
