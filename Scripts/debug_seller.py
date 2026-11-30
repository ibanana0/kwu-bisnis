import sys, json
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get, walk_find

for n in walk_find(119529, lambda n: True):
    cb = n.get('absoluteBounds', {})
    fills = n.get('fills') or []
    kinds = [f.get('type') for f in fills]
    print(f"{n['id']} {n.get('type'):10} {n.get('name')!r:22} {cb.get('width'):.0f}x{cb.get('height'):.0f} fills={kinds} chars={(n.get('characters') or '')[:30]!r}")
