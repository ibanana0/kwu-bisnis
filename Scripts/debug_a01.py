import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get

def walk_print(nid, depth=0):
    n = node_get(nid)
    if not n:
        return
    pad = '  ' * depth
    cb = n.get('absoluteBounds', {})
    print(f'{pad}{nid} {n.get("type"):10} {n.get("name")!r:30} chars={n.get("characters")!r} x={cb.get("x",0):.0f} y={cb.get("y",0):.0f} w={cb.get("width",0):.0f} h={cb.get("height",0):.0f}')
    for ch in n.get('children', []):
        walk_print(ch['id'], depth + 1)

print('=== A-01 Login (121527) ===')
walk_print(121527)
print()
print('=== A-02 Register (121539) ===')
walk_print(121539)
