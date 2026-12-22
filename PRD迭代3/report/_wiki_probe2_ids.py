import io, re

c = io.open('_wiki_probe2.xml', encoding='utf-8').read()

i = c.find('seq-marker="3.3.2.4"')
j = c.find('seq-marker="3.3.3"')
s = c[i:j]
print('=== 3.3.2.4 顶层块 ===')
# 列出 table 之前的 p
for m in re.finditer(r'<(p|h[1-4]|table) id="([^"]+)"[^>]*>(.*?)</\1>', s, re.S):
    txt = re.sub('<[^>]+>', '', m.group(3))
    print(m.group(1), m.group(2), '|', txt[:120])

print('\n=== 3.4 标题块 ===')
i = c.find('seq-marker="3.4"')
print(c[i-40:i+240])

print('\n=== 4.2 标签说明行原文 ===')
i = c.find('seq-marker="4.2"')
m = re.search(r'标签说明', c[i:])
print(c[i+m.start()-120:i+m.start()+340])
