import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import walk_find

for page, name in ((117671, 'Buyer'), (117672, 'Seller'), (117673, 'Curator')):
    hits = walk_find(page, lambda n: n.get('name') in ('Avatar image', 'Avatar')
                     or (n.get('name') or '').startswith('Avatar'))
    print(f'== {name}: {len(hits)}')
    for h in hits:
        cb = h.get('absoluteBounds', {})
        print(f"   {h['id']} {h.get('type'):9} {h.get('name')!r:16} x={cb.get('x'):.0f} y={cb.get('y'):.0f} {cb.get('width'):.0f}")
