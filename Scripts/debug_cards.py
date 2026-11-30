import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get, walk_find

for fid, nm in ((119038, 'P-02'), (121562, 'P-09')):
    print(f'== {nm} ({fid}) product cards ==')
    for n in walk_find(fid, lambda n: (n.get('name') or '').startswith('Card:')):
        cb = n.get('absoluteBounds', {})
        print(f'  {n["id"]} {n.get("name")!r} x={cb.get("x", 0):.0f} y={cb.get("y", 0):.0f} w={cb.get("width", 0):.0f} h={cb.get("height", 0):.0f}')
        for ch in n.get('children', []):
            cb2 = ch.get('absoluteBounds', {})
            print(f'    {ch["id"]} {ch.get("type")} {ch.get("name")!r} x={cb2.get("x", 0):.0f} y={cb2.get("y", 0):.0f}')
