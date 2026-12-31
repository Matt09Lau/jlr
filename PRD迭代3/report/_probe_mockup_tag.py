p = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
s = open(p, 'rb').read()[3:].decode('utf-8').split('\r\n')
for i in range(12665, 12678):
    print(i + 1, s[i][:220])
print('---- tagNote / tag rows ----')
for i, l in enumerate(s):
    if 'tagNote' in l or 'tag:' in l and 'dataIndex' in l:
        print(i + 1, l[:240])
