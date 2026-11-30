import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get

def dump(nid, depth=0, maxd=3):
    n = node_get(nid)
    if not n or depth > maxd:
        return
    cb = n.get('absoluteBounds', {})
    fills = [(f.get('type'), f.get('color')) for f in (n.get('fills') or [])]
    print('  ' * depth + f"{n['id']} {n.get('type'):9} {n.get('name')!r:30} "
          f"{cb.get('width'):.0f}x{cb.get('height'):.0f} fills={fills} "
          f"chars={(n.get('characters') or '')[:28]!r}")
    for ch in n.get('children', []):
        dump(ch['id'], depth + 1, maxd)

dump(120764)
