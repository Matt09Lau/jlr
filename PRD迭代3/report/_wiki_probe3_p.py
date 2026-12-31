import io, re, html
c = io.open('_wiki_probe3.xml', encoding='utf-8').read()
i = c.find('seq-marker="3.3.2.4"')
j = c.find('seq-marker="3.3.3"')
seg = c[i:j]
print('=== 3.3.2.4 非空 p ===')
for m in re.finditer(r'<p id="([^"]+)"[^>]*>(.*?)</p>', seg, re.S):
    txt = html.unescape(re.sub('<[^>]+>', '', m.group(2))).strip()
    if txt:
        print(' ', m.group(1), '|', txt[:160])
print('\n=== tables ===')
for m in re.finditer(r'<table id="([^"]+)"', seg):
    print(' ', m.group(1))
