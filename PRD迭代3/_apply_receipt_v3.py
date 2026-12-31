# -*- coding: utf-8 -*-
import subprocess, json, xml.etree.ElementTree as ET, sys, time

BASE = r"D:\数策\捷豹路虎项目"
DOC = "Nne8dluccoGoQ7xpEEGcgbXgn3e"
LARK_CMD = r"C:\Users\Windows\.workbuddy\binaries\node\cli-connector-packages\lark-cli.cmd"

def run_cli(args, timeout=240):
    cmd = [LARK_CMD] + args
    p = subprocess.run(cmd, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    out = p.stdout or ''
    err = p.stderr or ''
    try:
        j = json.loads(out)
    except Exception:
        print("NON-JSON output, rc=", p.returncode)
        print("STDOUT:", out[:2000])
        print("STDERR:", err[:2000])
        raise RuntimeError("lark-cli returned non-JSON")
    if not j.get('ok'):
        print("LARK CLI FAILED:", json.dumps(j, ensure_ascii=False)[:2500])
        raise RuntimeError("lark-cli ok=false")
    data = j.get('data', {})
    res = data.get('result')
    if res and res != 'success':
        print("LARK result != success:", json.dumps(j, ensure_ascii=False)[:2500])
        raise RuntimeError("result=" + str(res))
    warns = data.get('warnings') or []
    if warns:
        print("WARNINGS:", json.dumps(warns, ensure_ascii=False)[:1200])
    return j

def fetch_doc(save_name=None):
    j = run_cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml'])
    xml = j['data']['document']['content']
    rev = j['data']['document'].get('revision_id')
    if save_name:
        open(BASE + r'\PRD迭代3\\' + save_name, 'w', encoding='utf-8').write(xml)
    return xml, rev

def flat_blocks(xml_str):
    root = ET.fromstring('<root>' + xml_str + '</root>')
    out = []
    for ch in root:
        if ch.tag in ('ul', 'ol'):
            for li in ch:
                if li.tag == 'li':
                    out.append({'tag': 'li', 'id': li.attrib['id'], 'text': ''.join(li.itertext()).strip()})
        else:
            out.append({'tag': ch.tag, 'id': ch.attrib.get('id', ''), 'text': ''.join(ch.itertext()).strip()})
    return out

def find_ch_range(F, prefix, next_prefix):
    starts = [i for i, b in enumerate(F) if b['tag'] in ('h1', 'h2') and b['text'].startswith(prefix)]
    assert len(starts) == 1, (prefix, starts)
    s = starts[0]
    if next_prefix:
        ends = [i for i, b in enumerate(F) if i > s and b['tag'] in ('h1', 'h2') and b['text'].startswith(next_prefix)]
        assert len(ends) == 1, (next_prefix, ends)
        e = ends[0] - 1
    else:
        e = len(F) - 1
    return s, e

specs = [
    ('ch3', '三、1 月底收料', '三、', None),        # prefix to identify chapter, next chapter prefix = None (end of doc)
    ('ch2', '二、目前待完成需求', '二、', '三、'),
    ('ch1', '一、付款里程碑', '一、', '二、'),
]
# note: tuple format (name, prefix, self_h2_prefix, next_h2_prefix)
for name, prefix, self_p, next_p in specs:
    xml0, rev0 = fetch_doc()
    F0 = flat_blocks(xml0)
    s, e = find_ch_range(F0, prefix, next_p)
    anchor_id = F0[e]['id']
    assert anchor_id, f"{name}: anchor has no id: {F0[e]}"
    print(f"[{name}] before rev={rev0}: replacing {e-s+1} old blocks (anchor after last old block {anchor_id})")

    rel = f"./PRD迭代3/_rc_v3_{name}.xml"
    run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
             '--block-id', anchor_id, '--doc-format', 'xml', '--content', '@' + rel], timeout=300)

    xml1, rev1 = fetch_doc()
    F1 = flat_blocks(xml1)
    hits = [i for i, b in enumerate(F1) if b['tag'] in ('h1', 'h2') and b['text'].startswith(self_p)]
    assert len(hits) == 2, f"{name}: expected 2 chapter headings after insert, got {hits}: {[F1[h]['text'] for h in hits]}"
    i_old, i_new = hits[0], hits[1]
    del_start = F1[i_old]['id']
    del_end = F1[i_new - 1]['id']
    assert del_start and del_end
    print(f"[{name}] inserted at rev={rev1}; deleting old range {del_start} .. {del_end} ({i_new - i_old} blocks)")

    run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--start-block-id', del_start, '--end-block-id', del_end])

xml_final, rev_f = fetch_doc(save_name='_receipt_plan_v3_final.xml')
open(BASE + r'\PRD迭代3\_receipt_plan_v3_final.xml', 'w', encoding='utf-8').write(xml_final)
print("DONE. final revision:", rev_f, "xml len:", len(xml_final))
