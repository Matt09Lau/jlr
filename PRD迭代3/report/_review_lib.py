import json, subprocess, io, os, re, html, xml.etree.ElementTree as ET

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = os.path.dirname(os.path.abspath(__file__))


def cli(args, timeout=180):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE, timeout=timeout)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:2000], 'err': r.stderr[:800]}


def fetch(save=None):
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    doc = d['data']['document']
    c = doc['content']
    if save:
        io.open(os.path.join(BASE, save), 'w', encoding='utf-8').write(c)
    return doc


def refmap(doc, save='_review_refmap.json'):
    p = os.path.join(BASE, save)
    io.open(p, 'w', encoding='utf-8').write(json.dumps(doc.get('reference_map', {}), ensure_ascii=False))
    return '@' + save


def update(cmd, content=None, bid=None, start=None, end=None, rm=None, expect=True):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--as', 'user']
    if content is not None:
        if content.startswith('@') or len(content) < 4000:
            a += ['--content', content]
        else:
            p = os.path.join(BASE, '_tmp_content.xml')
            io.open(p, 'w', encoding='utf-8').write(content)
            a += ['--content', '@_tmp_content.xml']
        a += ['--doc-format', 'xml']
    if rm:
        a += ['--reference-map', rm]
    if bid:
        a += ['--block-id', bid]
    if start and end:
        a += ['--start-block-id', start, '--end-block-id', end]
    d = cli(a)
    ok = d.get('ok') and d.get('data', {}).get('result') in ('success', 'partial_success')
    if expect:
        assert ok, (a[:6], d)
    return d


def esc(s):
    return html.escape(s, quote=False)


def table(headers, rows, widths):
    h = '<colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'
    h += '<thead><tr>' + ''.join('<th vertical-align="top"><p>%s</p></th>' % esc(x) for x in headers) + '</tr></thead>'
    b = '<tbody>'
    for row in rows:
        b += '<tr>' + ''.join('<td vertical-align="top"><p>%s</p></td>' % x for x in row) + '</tr>'
    b += '</tbody>'
    return '<table>' + h + b + '</table>'


def get_table(c, marker_a, marker_b):
    i = c.find('seq-marker="' + marker_a + '"')
    j = c.find('seq-marker="' + marker_b + '"', i + 1)
    seg = c[i:j] if j > 0 else c[i:]
    m = re.search(r'<table id="([^"]+)"', seg)
    assert m, 'no table in ' + marker_a
    tid = m.group(1)
    st = i + m.start()
    en = c.find('</table>', st) + 8
    frag = c[st:en]
    return tid, frag


def parse_table(frag):
    tb = ET.fromstring(frag)
    rows = []
    for tr in tb.iter('tr'):
        cells = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
        if cells:
            rows.append(cells)
    return rows


def check_comments(doc, expect_min=1):
    c = doc['content']
    cms = doc.get('reference_map', {}).get('comments', {})
    alive = []
    for k, v in cms.items():
        m = re.search(r'block-id="([^"]+)"', v.get('data', ''))
        alive.append((k, bool(m and m.group(1) in c)))
    print('REV', doc.get('revision_id'), 'COMMENTS', len(cms), 'ALL_ALIVE', all(x[1] for x in alive))
    for k, ok in sorted(alive, key=lambda x: int(x[0][1:])):
        if not ok:
            print('  !! MISSING', k)
    return cms
