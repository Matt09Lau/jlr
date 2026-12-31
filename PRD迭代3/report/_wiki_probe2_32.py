import io, re, html

c = io.open('_wiki_probe2.xml', encoding='utf-8').read()
i = c.find('seq-marker="3.2"')
j = c.find('seq-marker="3.3"')
s = c[i:j]
print('=== 3.2 RAW XML ===')
print(s[:3500])
print('\n=== TEXT ===')
print(html.unescape(re.sub('<[^>]+>', ' ', s)))
