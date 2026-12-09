# -*- coding: utf-8 -*-
"""合并菜单树 + 各模块动作，输出最终有序权限项行数据 _perm_rows.json。"""
import json, os
from collections import OrderedDict

ROOT = os.path.dirname(os.path.abspath(__file__))
MOD_FILES = [
    ('DM需求预测', '_perm_mod_DM.json'),
    ('数据平台元数据', '_perm_mod_DPM.json'),
    ('CSPP', '_perm_mod_CSPP.json'),
    ('DM工具平台', '_perm_mod_DMTOOL.json'),
    ('资源', '_perm_mod_RES.json'),
    ('文件', '_perm_mod_FILE.json'),
    ('集成应用', '_perm_mod_EIP.json'),
    ('消息', '_perm_mod_MSG.json'),
    ('业务审计', '_perm_mod_AUDIT.json'),
    ('触发器', '_perm_mod_TRIG.json'),
    ('系统配置', '_perm_mod_SYS.json'),
    ('管理中心', '_perm_mod_MC.json'),
    ('应用中心', '_perm_mod_APP.json'),
]
TYPE_MAP = {'VIEW_ACTION': '操作-按钮', 'SERVER_ACTION': '操作-服务', 'URL_ACTION': '操作-链接', 'CLIENT_ACTION': '操作-前端'}


def load_tree():
    d = json.loads(open(os.path.join(ROOT, '_perm_tree_api.json'), encoding='utf-8-sig').read())
    return json.loads(d['data']['resourcePermissionNodeQuery']['fetchNode']['nodesJson'])


def load_mod(fname):
    d = json.loads(open(os.path.join(ROOT, fname), encoding='utf-8-sig').read())
    return json.loads(d['data']['resourcePermissionNodeQuery']['fetchNode']['nodesJson'])


def main():
    tree = load_tree()

    # 1. 菜单索引：code(module,name/action) -> 菜单节点
    menu_by_id = OrderedDict()
    code2id = {}
    order = []          # 按树顺序的菜单节点 id

    def walk(nodes, parents):
        for n in nodes:
            nt = n.get('nodeType')
            if nt in ('MENU', 'HOMEPAGE'):
                menu_by_id[n['id']] = {'node': n, 'parents': parents}
                order.append(n['id'])
                for k in (n.get('name'), n.get('action')):
                    if k:
                        code2id[(n.get('module'), k)] = n['id']
            walk(n.get('nodes') or [], parents + (n,))

    walk(tree, ())

    # 2. 各模块动作 -> 菜单
    act_by_menu = {}
    hidden = OrderedDict()     # (module, code) -> [actions]
    for module, fname in MOD_FILES:
        for a in load_mod(fname):
            segs = [s for s in (a.get('path') or '').split('/') if s]
            code = segs[1] if len(segs) > 1 else ''
            mid = code2id.get((a.get('module'), code)) or code2id.get((module, code))
            if mid is None:
                hidden.setdefault((module, code), []).append(a)
                continue
            act_by_menu.setdefault(mid, []).append(a)

    def chain_of(mid):
        m = menu_by_id[mid]
        names = [p['displayValue'] for p in m['parents'] if p.get('nodeType') == 'MENU']
        return ' > '.join(names) if names else '—'

    def module_of(mid, fallback=''):
        m = menu_by_id[mid]
        for p in m['parents']:
            if p.get('nodeType') == 'MODULE':
                return p['displayValue']
        return fallback

    rows = []      # dict(module, chain, page, perm, ptype, code, source)
    pages = []     # 页面汇总

    def add_page(module, chain, page, code, acts, source='权限树'):
        perms = []
        rows.append({'module': module, 'chain': chain, 'page': page,
                     'perm': page, 'ptype': '页面访问', 'code': code, 'source': source})
        for a in acts:
            perms.append(a['displayValue'].strip())
            rows.append({'module': module, 'chain': chain, 'page': page,
                         'perm': a['displayValue'].strip(),
                         'ptype': TYPE_MAP.get(a.get('nodeType'), a.get('nodeType') or ''),
                         'code': a.get('action', ''), 'source': source})
        pages.append({'module': module, 'chain': chain, 'page': page,
                      'count': len(acts) + 1,
                      'perms': '、'.join(perms) if perms else '（无操作项）',
                      'source': source})

    # 顶部栏（修改密码）
    for n in tree:
        if n['displayValue'] == '顶部栏':
            for c in n.get('nodes') or []:
                rows.append({'module': '顶部栏', 'chain': '顶部栏', 'page': '顶部栏',
                             'perm': c['displayValue'].strip(), 'ptype': TYPE_MAP.get(c.get('nodeType'), ''),
                             'code': c.get('action', ''), 'source': '权限树'})
            pages.append({'module': '顶部栏', 'chain': '顶部栏', 'page': '顶部栏',
                          'count': len(n.get('nodes') or []),
                          'perms': '、'.join(c['displayValue'].strip() for c in (n.get('nodes') or [])),
                          'source': '权限树'})

    for mid in order:
        m = menu_by_id[mid]
        n = m['node']
        acts = act_by_menu.get(mid, [])
        module = module_of(mid)
        if n.get('nodeType') == 'HOMEPAGE':
            add_page(module, n['displayValue'], n['displayValue'], 'homepage', acts, '权限树')
        else:
            add_page(module, chain_of(mid), n['displayValue'], n.get('action') or n.get('name') or '', acts, '权限树')

    # 隐藏/未挂菜单的动作
    for (module, code), acts in hidden.items():
        page = (acts[0].get('menuName') or code).strip()
        add_page(module, '（未挂载菜单）', page, code, acts, '隐藏菜单')

    print('rows', len(rows), 'pages', len(pages), 'hidden group', len(hidden))
    # 去重：同模块同路径同权限项同编码只保留一条（系统里动作列表偶有重复下发）
    seen = set()
    dedup = []
    for r in rows:
        k = (r['module'], r['chain'], r['page'], r['perm'], r['code'], r['ptype'])
        if k in seen:
            continue
        seen.add(k)
        dedup.append(r)
    if len(dedup) != len(rows):
        print('dedup removed', len(rows) - len(dedup))
    rows = dedup
    # 页面汇总数量以去重后的行为准
    from collections import Counter as _C
    cnt = _C((p['module'], p['chain'], p['page']) for p in pages)
    real = _C((r['module'], r['chain'], r['page']) for r in rows)
    for p in pages:
        k = (p['module'], p['chain'], p['page'])
        if cnt[k] == 1 and real.get(k):
            p['count'] = real[k]
    json.dump({'rows': rows, 'pages': pages}, open(os.path.join(ROOT, '_perm_rows.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    from collections import Counter
    print(Counter(r['module'] for r in rows))
    for r in rows[:12]:
        print(r['module'], '|', r['chain'], '|', r['perm'], '|', r['ptype'])


if __name__ == '__main__':
    main()
