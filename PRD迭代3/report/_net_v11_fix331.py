# -*- coding: utf-8 -*-
"""Se5pd V11：补 3.3.1.1.1 第 3 条起始点/顺序/双链路衔接，并同步第 4 条汇总口径"""
import json, subprocess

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
        return {'ok': False, 'raw': r.stdout[:800], 'err': r.stderr[:400]}


def rep(bid, content, tag):
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
             '--content', content, '--block-id', bid, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + tag + ('' if ok else ' | ' + str(d.get('error') or d.get('data'))[:400]))
    assert ok, (tag, d)


def fetch(path):
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    doc = d['data']['document']
    open(path, 'w', encoding='utf-8').write(doc['content'])
    print('FETCH rev', doc['revision_id'], '->', path)
    return doc['content']


STEP3 = (
    '<li seq="3" seq-marker="3. ">逐段扣减：按第 1 步当年段（计算日期所在月起逐月）→ 第 2 步跨年段（k＝1~9 逐年）'
    '的期间顺序依次推进，每段使用该段算出的「单日使用量」「可扣天数」；并拆成两条独立链路并行扣减：'
    '可用链路以 本报表.全网可用库存数量 为起扣库存（产出可用天数、可用月数），'
    '预期链路以 本报表.全网预期库存数量 为起扣库存（产出预期库存天数、预期库存月数）。'
    '<ol>'
    '<li seq="1" seq-marker="a. ">段初剩余库存：第 1 段取对应链路的起扣库存，其后每段取上一段的「每段末剩余库存」；</li>'
    '<li seq="2" seq-marker="b. ">每段实际可用天数 ＝ IF(单日使用量 ＝ 0, 0, MIN(可扣天数, 段初剩余库存 ÷ 单日使用量))；单日使用量 ＝ 0 时该段不扣减；</li>'
    '<li seq="3" seq-marker="c. ">每段使用数量 ＝ 单日使用量 × 每段实际可用天数（等价于 MIN(段初剩余库存, 单日使用量 × 可扣天数)）；</li>'
    '<li seq="4" seq-marker="d. ">每段末剩余库存 ＝ 段初剩余库存 − 每段使用数量；末剩余库存 ＝ 0 后，后续各段的实际可用天数与使用数量均为 0。</li>'
    '</ol></li>'
)

STEP4 = (
    '<li seq="4" seq-marker="4. ">汇总：两条链路分别汇总——'
    '可用天数 ＝ 可用链路各段实际可用天数之和，可用月数 ＝ 可用天数 ÷ 30；'
    '预期库存天数 ＝ 预期链路各段实际可用天数之和，预期库存月数 ＝ 预期库存天数 ÷ 30；均保留 2 位小数。</li>'
)

if __name__ == '__main__':
    rep('doxcnuJqhkBSgZfsTv1p1msLkye', STEP3, '3.3.1.1.1 第3条 起始点+顺序+双链路')
    xml = fetch('_net_v11_mid.xml')
    # replace 会换 id，重新定位第 4 条
    import re
    m = re.search(r'<li id="([^"]+)" seq-marker="4\. ">汇总：', xml)
    assert m, '第4条未找到'
    rep(m.group(1), STEP4, '3.3.1.1.1 第4条 双链路汇总')
    final = fetch('_net_v11_after.xml')
    assert '段初剩余库存：第 1 段取对应链路的起扣库存' in final
    assert '可用链路以 本报表.全网可用库存数量 为起扣库存' in final
    assert '两条链路分别汇总' in final
    print('VERIFY OK')
