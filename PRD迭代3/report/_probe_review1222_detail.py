import io, re, html, xml.etree.ElementTree as ET
c = io.open('_review1222_before.xml', encoding='utf-8').read()

def blocks(a, b=None):
    i = c.find('seq-marker="' + a + '"')
    j = c.find('seq-marker="' + b + '"', i + 1) if b else len(c)
    s = c[max(0, i - 100):j]
    print('\n########', a, '########')
    for m in re.finditer(r'<(p|h[1-4]|li|table|sheet|img)\b([^>]*)>(.*?)(?:</\1>|$)', s, re.S):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        bid = re.search(r'id="([^"]+)"', attrs)
        txt = html.unescape(re.sub('<[^>]+>', ' ', inner))
        txt = re.sub(r'\s+', ' ', txt).strip()
        if tag == 'table':
            print('TABLE', bid.group(1) if bid else '?', 'attrs', attrs[:110], 'innerlen', len(inner))
        elif tag == 'sheet':
            print('SHEET', attrs[:220])
        else:
            print(tag.upper(), (bid.group(1) if bid else '?')[:16], txt[:180])

for a, b in [('3.3.1.1', '3.3.1.2'), ('3.3.1.2', '3.3.2'),
             ('3.3.2.1', '3.3.2.2'), ('3.3.2.2', '3.3.2.3'),
             ('3.3.2.3', '3.3.2.4'), ('3.3.4.1', '3.3.4.2'),
             ('3.3.4.2', '3.4')]:
    blocks(a, b)

# 3.4 table structure
i = c.find('seq-marker="3.4"')
j = c.find('seq-marker="3.5"')
seg = c[i:j]
print('\n######## 3.4 tables ########', re.findall(r'<table id="([^"]+)"', seg))
for m in re.finditer(r'<table id="([^"]+)"([^>]*)>(.*?)</table>', seg, re.S):
    tb = ET.fromstring('<table>' + m.group(3) + '</table>')
    rows = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb.iter('tr')]
    rows = [r for r in rows if r]
    print('TABLE', m.group(1), 'rows', len(rows))
    for r in rows[:3]: print('  ', r)
    print('   ...')
    for r in rows[-3:]: print('  ', r)
    io.open('_review1222_34_rows.txt', 'w', encoding='utf-8').write('\n'.join('|'.join(r) for r in rows))

# 4.2 table
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:])
if m:
    ts = i + m.start(); te = c.find('</table>', ts) + 8
    tb = ET.fromstring(c[ts:te])
    rows = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb.iter('tr')]
    rows = [r for r in rows if r]
    print('\n######## 4.2 TABLE', m.group(1), len(rows), '########')
    for r in rows: print(' ', r[0], '|', (r[2][:60] if len(r) > 2 else ''))
