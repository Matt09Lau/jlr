import io, re, html

c = io.open('_wiki_probe2.xml', encoding='utf-8').read()

def seg(a, b):
    i = c.find('seq-marker="' + a + '"')
    j = c.find('seq-marker="' + b + '"')
    return c[i:j]

def text(s):
    return html.unescape(re.sub('<[^>]+>', ' ', s))

for a, b in [('3.3.2.4', '3.3.3'), ('3.4', '3.5'), ('4.2', None)]:
    s = seg(a, b) if b else c[c.find('seq-marker="' + a + '"'):]
    print('\n\n============', a, '============')
    print('LEN', len(s))
    print(text(s)[:6000])
    print('--- TABLES ---')
    for m in re.finditer(r'<table id="([^"]+)"[^>]*>', s):
        print('TABLE', m.group(1))
