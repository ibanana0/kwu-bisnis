import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get, walk_find

for nm in ['Masuk', 'Daftar', 'Beli']:
    found = walk_find(117671, lambda n: n.get('name') == nm)
    print(f'name={nm!r}: count={len(found)}')
    for n in found[:5]:
        cb = n.get('absoluteBounds', {})
        print(f'  {n["id"]} {n.get("type")} x={cb.get("x", 0):.0f} y={cb.get("y", 0):.0f}')
