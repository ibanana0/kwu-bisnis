import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get

def walk_print(nid, depth=0, maxd=4):
    n = node_get(nid)
    if not n or depth > maxd:
        return
    cb = n.get('absoluteBounds', {})
    pad = '  ' * depth
    print(f'{pad}{nid} {n.get("type"):10} {n.get("name")!r:26} chars={(n.get("characters") or "")[:45]!r} x={cb.get("x", 0):.0f} y={cb.get("y", 0):.0f} w={cb.get("width", 0):.0f} h={cb.get("height", 0):.0f}')
    for ch in n.get('children', []):
        walk_print(ch['id'], depth + 1, maxd)

print('=== P-08 Wishlist ===')
walk_print(121551)
