import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import walk_find, node_get

targets = {118730: 'P-01', 119038: 'P-02', 119471: 'P-03', 120568: 'P-06',
           120662: 'P-07', 121562: 'P-09'}
for fid, nm in targets.items():
    boxes = walk_find(fid, lambda n: n.get('type') == 'RECTANGLE'
                      and any('image' in str(f.get('type', '')).lower()
                              for f in (n.get('fills') or [])))
    nobox = walk_find(fid, lambda n: (n.get('name') or '').lower().find('photo') >= 0
                      and n.get('type') == 'RECTANGLE')
    print(f'== {nm}')
    for n in nobox:
        cb = n.get('absoluteBounds', {})
        has_img = any('image' in str(f.get('type', '')).lower()
                      for f in (n.get('fills') or []))
        print(f"   {n['id']} {n.get('name')!r:24} {cb.get('width'):.0f}x{cb.get('height'):.0f} img={has_img}")
