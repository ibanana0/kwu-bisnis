import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get, walk_find

P09 = 121562
for n in walk_find(P09, lambda n: (n.get('name') or '').startswith('Card:')):
    cb = n.get('absoluteBounds', {})
    print(f'CARD {n["id"]} {n.get("name")!r} x={cb.get("x")} y={cb.get("y")} w={cb.get("width")} h={cb.get("height")}')
    for ch in n.get('children', []):
        c2 = ch.get('absoluteBounds', {})
        print(f'   {ch["id"]} {ch.get("type"):10} {ch.get("name")!r:16} ry={c2.get("y", 0) - cb.get("y", 0):.0f} rx={c2.get("x", 0) - cb.get("x", 0):.0f} w={c2.get("width"):.0f} h={c2.get("height"):.0f} fill={ch.get("fill")} chars={(ch.get("characters") or "")[:40]!r}')
    print()
