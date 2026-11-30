import sys, json
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get

for nid in (118769, 118779, 118925, 118964, 121528, 121542):
    n = node_get(nid)
    print(f'== {nid} {n.get("name")!r} {n.get("type")}')
    for ch in n.get('children', []):
        cb = ch.get('absoluteBounds', {})
        print(f'   child {ch["id"]} {ch.get("type")} name={ch.get("name")!r} chars={ch.get("characters")!r} y={cb.get("y", 0):.0f}')
    print()
