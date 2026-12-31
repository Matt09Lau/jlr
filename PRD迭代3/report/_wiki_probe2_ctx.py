import io, re, html

c = io.open('_wiki_probe2.xml', encoding='utf-8').read()

def seg(a, b):
    i = c.find('seq-marker="' + a + '"')
    j = c.find('seq-marker="' + b + '"')
    return c[i:j]

def text(s):
    return html.unescape(re.sub('<[^>]+>', ' ', s))

for a, b in [('3.3.2', '3.3.2.4'), ('3.3.2.4', '3.3.3')]:
    s = seg(a, b) if b else c[c.find('seq-marker="' + a + '"'):]
    print('\n\n============', a, '->', b, '============')
    print(text(s)[:5000])

# 标签说明表原始 XML
s = seg('3.3.2.4', '3.3.3')
m = re.search(r'<table id="([^"]+)"[^>]*>.*?</table>', s, re.S)
print('\n\n=== 标签说明表 TABLE ID:', m.group(1) if m else '?', '===')
print(m.group(0) if m else 'NO TABLE')

# 3.4 表头几行原始
s = seg('3.4', '3.5')
m = re.search(r'<table id="([^"]+)"[^>]*>.*?</table>', s, re.S)
print('\n\n=== 3.4 TABLE ID:', m.group(1) if m else '?', 'first rows ===')
print(m.group(0)[:1800] if m else 'NO TABLE')
