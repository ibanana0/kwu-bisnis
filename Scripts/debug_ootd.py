import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get

n = node_get(119814)
cb = n.get('absoluteBounds', {})
print('card', cb)
for ch in n.get('children', []):
    b = ch.get('absoluteBounds', {})
    chars = (ch.get('characters') or '')[:32]
    print(f"  {ch['id']} {ch.get('type'):9} {ch.get('name')!r:22} "
          f"x={b.get('x', 0) - cb.get('x', 0):.0f} y={b.get('y', 0) - cb.get('y', 0):.0f} chars={chars!r}")
